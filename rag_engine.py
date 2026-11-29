
import re

import chromadb
from openai import OpenAI

from config import (
    API_KEY, BASE_URL, LLM_MODEL, EMBEDDING_MODEL,
    CHROMA_PATH, COLLECTION_NAME, TOP_K,
    DISTANCE_THRESHOLD, API_TIMEOUT
)
from logger import logger


# --------------------------------------------------
# RETRIEVAL SETTINGS
# --------------------------------------------------

MAX_EXPANDED_QUERIES = 4
RESULTS_PER_QUERY = 2
MAX_CONTEXT_CHUNKS = 6

# Separate candidate threshold for expanded queries.
# The original DISTANCE_THRESHOLD remains unchanged.
EXPANDED_QUERY_DISTANCE_THRESHOLD = 0.95


# --------------------------------------------------
# API CLIENT
# --------------------------------------------------

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=API_TIMEOUT
)


# --------------------------------------------------
# CHROMADB CONNECTION
# --------------------------------------------------

client_db = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client_db.get_collection(name=COLLECTION_NAME)

logger.info(
    "ChromaDB path: %s | Collection: %s | Records: %d",
    CHROMA_PATH, COLLECTION_NAME, collection.count()
)


# --------------------------------------------------
# DATABASE DIAGNOSTICS
# --------------------------------------------------

all_ids = collection.get(include=[])["ids"]

gas_ids = [
    item for item in all_ids
    if item.startswith("ethereum_gas_explainer")
]

logger.info("Gas-specific records: %s", gas_ids)

if gas_ids:
    try:
        gas_records = collection.get(
            ids=gas_ids,
            include=["embeddings", "metadatas"]
        )

        logger.info(
            "Gas embedding diagnostics: %s",
            [
                (
                    record_id,
                    len(embedding) if embedding is not None else None,
                    metadata
                )
                for record_id, embedding, metadata in zip(
                    gas_records["ids"],
                    gas_records["embeddings"],
                    gas_records["metadatas"]
                )
            ]
        )

    except Exception:
        logger.exception("Gas embedding diagnostics failed.")

else:
    logger.warning("No gas-specific records found in the collection.")


# --------------------------------------------------
# QUERY EXPANSION
# --------------------------------------------------

def expand_question(question):
    """
    Generate focused search queries from the original question.
    Fall back to the original question if expansion fails.
    """

    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a search-query expansion assistant. "
                        "Generate up to four focused search queries "
                        "covering different aspects of the original "
                        "question. Use only concepts present in it. "
                        "Do not answer the question. "
                        "Return one query per line, without explanations."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            temperature=0
        )

        expansion_text = response.choices[0].message.content or ""

        expanded_queries = []

        for line in expansion_text.splitlines():

            line = re.sub(
                r"^\s*(?:[-*•]|\d+[.)])\s*",
                "",
                line
            ).strip()

            if (
                line
                and line.lower() != question.lower()
                and line not in expanded_queries
            ):
                expanded_queries.append(line)

        queries = (
            [question]
            + expanded_queries[:MAX_EXPANDED_QUERIES]
        )

        logger.info("Expanded search queries: %s", queries)

        return queries

    except Exception:
        logger.exception(
            "Query expansion failed. Using original question."
        )

        return [question]


# --------------------------------------------------
# MULTI-QUERY RETRIEVAL
# --------------------------------------------------

def retrieve_documents(question):
    """
    Retrieve candidates separately for each expanded query.

    Keep the best distance for duplicate chunks, apply the
    expanded-query candidate threshold, and return up to
    MAX_CONTEXT_CHUNKS ranked documents.
    """

    queries = expand_question(question)

    embedding_response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=queries
    )

    query_embeddings = [
        item.embedding
        for item in embedding_response.data
    ]

    results = collection.query(
        query_embeddings=query_embeddings,
        n_results=RESULTS_PER_QUERY
    )

    retrieved_documents = {}

    for query_index, query_ids in enumerate(results["ids"]):

        for document_index, chunk_id in enumerate(query_ids):

            distance = results["distances"][query_index][document_index]
            document = results["documents"][query_index][document_index]

            if distance > EXPANDED_QUERY_DISTANCE_THRESHOLD:
                continue

            if chunk_id not in retrieved_documents:

                retrieved_documents[chunk_id] = {
                    "id": chunk_id,
                    "text": document,
                    "distance": distance
                }

            elif distance < retrieved_documents[chunk_id]["distance"]:

                retrieved_documents[chunk_id]["distance"] = distance

    ranked_documents = sorted(
        retrieved_documents.values(),
        key=lambda item: item["distance"]
    )

    logger.info(
        "Combined retrieval results: %s",
        [
            (item["id"], round(item["distance"], 4))
            for item in ranked_documents
        ]
    )

    selected_documents = ranked_documents[:MAX_CONTEXT_CHUNKS]

    # If query expansion failed, retain the original threshold.
    if len(queries) == 1:

        selected_documents = [
            item for item in selected_documents
            if item["distance"] <= DISTANCE_THRESHOLD
        ][:TOP_K]

    return selected_documents


# --------------------------------------------------
# MAIN RAG PIPELINE
# --------------------------------------------------

def ethereum_rag(question):

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must not be empty.")

    logger.info("Processing question: %s", question)

    try:

        sources = retrieve_documents(question)

        if not sources:

            logger.info("No relevant documents found.")

            return {
                "answer": (
                    "The available documents do not provide "
                    "sufficient information."
                ),
                "sources": []
            }

        context = "\n\n".join(
            f"Source: {item['id']}\n{item['text']}"
            for item in sources
        )

        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer using only the supplied context. "
                        "Do not introduce unsupported facts. "
                        "Address every distinct stage or aspect "
                        "explicitly requested in the question. "
                        "Present the explanation in a logical order. "
                        "If the supplied sources do not cover a stage, "
                        "clearly identify the missing information "
                        "instead of guessing."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question: {question}"
                    )
                }
            ],
            temperature=0
        )

        answer = response.choices[0].message.content.strip()

        logger.info(
            "Answer generated successfully. Sources: %d",
            len(sources)
        )

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception:
        logger.exception("RAG processing failed.")
        raise
