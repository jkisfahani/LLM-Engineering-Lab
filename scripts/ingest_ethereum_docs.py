import re
from html.parser import HTMLParser
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb
from openai import OpenAI

from config import (
    API_KEY,
    BASE_URL,
    EMBEDDING_MODEL,
    CHROMA_PATH,
    COLLECTION_NAME,
    API_TIMEOUT,
    PROJECT_DIR
)


# --------------------------------------------------
# Configuration
# --------------------------------------------------

DOCS_DIR = PROJECT_DIR / "data" / "ethereum_docs"

SOURCES = {
    "gas_and_fees": (
        "Gas and Fees",
        "https://ethereum.org/en/developers/docs/gas/"
    ),
    "transactions": (
        "Ethereum Transactions",
        "https://ethereum.org/en/developers/docs/transactions/"
    ),
    "blocks": (
        "Ethereum Blocks",
        "https://ethereum.org/en/developers/docs/blocks/"
    ),
    "evm": (
        "Ethereum Virtual Machine",
        "https://ethereum.org/en/developers/docs/evm/"
    ),
    "eip_1559": (
        "EIP-1559: Fee Market Change for ETH 1.0 Chain",
        "https://eips.ethereum.org/EIPS/eip-1559"
    )
}

CHUNK_SIZE = 900
EMBEDDING_BATCH_SIZE = 32


# --------------------------------------------------
# HTML text extraction
# --------------------------------------------------

class DocumentParser(HTMLParser):

    SKIP_TAGS = {
        "script", "style", "nav", "footer",
        "header", "aside", "noscript", "svg"
    }

    BLOCK_TAGS = {
        "p", "div", "section", "article", "main",
        "h1", "h2", "h3", "h4", "li",
        "ul", "ol", "br", "tr", "blockquote"
    }

    VOID_TAGS = {
        "area", "base", "br", "col", "embed",
        "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"
    }

    def __init__(self):
        super().__init__()
        self.stack = []
        self.main_depth = 0
        self.title_depth = 0
        self.all_text = []
        self.main_text = []
        self.title_text = []

    def handle_starttag(self, tag, attrs):
        parent_skip = self.stack[-1][1] if self.stack else False
        is_skip = parent_skip or tag in self.SKIP_TAGS
        is_main = tag in {"main", "article"} and not is_skip
        is_title = tag == "title" and not is_skip

        if tag not in self.VOID_TAGS:
            self.stack.append((tag, is_skip, is_main, is_title))

        if is_main:
            self.main_depth += 1

        if is_title:
            self.title_depth += 1

        if not is_skip and tag in self.BLOCK_TAGS:
            self.all_text.append("\n")
            if self.main_depth:
                self.main_text.append("\n")

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                removed = self.stack[i:]
                self.stack = self.stack[:i]

                for _, _, is_main, is_title in removed:
                    if is_main:
                        self.main_depth -= 1
                    if is_title:
                        self.title_depth -= 1
                break

        if tag in self.BLOCK_TAGS:
            self.all_text.append("\n")
            if self.main_depth:
                self.main_text.append("\n")

    def handle_data(self, data):
        if self.stack and self.stack[-1][1]:
            return

        self.all_text.append(data)

        if self.main_depth:
            self.main_text.append(data)

        if self.title_depth:
            self.title_text.append(data)


def extract_document(path):

    html = path.read_text(encoding="utf-8", errors="replace")

    parser = DocumentParser()
    parser.feed(html)

    main_content = "".join(parser.main_text).strip()
    all_content = "".join(parser.all_text).strip()

    content = main_content if main_content else all_content
    title = " ".join("".join(parser.title_text).split())

    if len(content) < 200:
        raise ValueError(f"Insufficient text extracted from {path.name}")

    return title, content


# --------------------------------------------------
# Text chunking
# --------------------------------------------------

def create_chunks(text, max_size=CHUNK_SIZE):

    paragraphs = [
        re.sub(r"\s+", " ", p).strip()
        for p in text.splitlines()
        if p.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:

        while len(paragraph) > max_size:
            if current:
                chunks.append(current)
                current = ""

            split_at = paragraph.rfind(" ", 0, max_size)

            if split_at < 1:
                split_at = max_size

            chunks.append(paragraph[:split_at].strip())
            paragraph = paragraph[split_at:].strip()

        if not paragraph:
            continue

        if current and len(current) + len(paragraph) + 1 > max_size:
            chunks.append(current)
            current = paragraph
        else:
            current = f"{current} {paragraph}".strip()

    if current:
        chunks.append(current)

    return chunks


# --------------------------------------------------
# API and ChromaDB
# --------------------------------------------------

def main():

    api_client = OpenAI(
        base_url=BASE_URL,
        api_key=API_KEY,
        timeout=API_TIMEOUT
    )

    db = chromadb.PersistentClient(path=str(CHROMA_PATH))
    collection = db.get_collection(name=COLLECTION_NAME)

    print("Existing chunks:", collection.count())

    total_added = 0

    for doc_key, (default_title, source_url) in SOURCES.items():

        file_path = DOCS_DIR / f"{doc_key}.html"

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        print(f"\nProcessing: {file_path.name}")

        html_title, text = extract_document(file_path)
        chunks = create_chunks(text)

        if not chunks:
            raise ValueError(f"No chunks created for {file_path.name}")

        print("Title:", html_title or default_title)
        print("Extracted characters:", len(text))
        print("Chunks:", len(chunks))

        for start in range(0, len(chunks), EMBEDDING_BATCH_SIZE):

            batch = chunks[start:start + EMBEDDING_BATCH_SIZE]

            response = api_client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=batch
            )

            embeddings = [
                item.embedding
                for item in sorted(response.data, key=lambda x: x.index)
            ]

            ids = [
                f"{doc_key}_{i:03d}"
                for i in range(start + 1, start + len(batch) + 1)
            ]

            metadatas = [
                {
                    "document_id": doc_key,
                    "source": doc_key,
                    "source_url": source_url,
                    "title": html_title or default_title,
                    "chunk_index": start + i
                }
                for i in range(len(batch))
            ]

            collection.upsert(
                ids=ids,
                documents=batch,
                embeddings=embeddings,
                metadatas=metadatas
            )

        total_added += len(chunks)
        print("Stored successfully:", len(chunks))

    print("\nIngestion completed.")
    print("New documentation chunks:", total_added)
    print("Total collection chunks:", collection.count())


if __name__ == "__main__":
    main()