
import chromadb
from openai import OpenAI

from config import (
    API_KEY, BASE_URL, LLM_MODEL, EMBEDDING_MODEL,
    CHROMA_PATH, COLLECTION_NAME, TOP_K,
    DISTANCE_THRESHOLD, API_TIMEOUT
)
from logger import logger

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    timeout=API_TIMEOUT
)

client_db = chromadb.PersistentClient(path=str(CHROMA_PATH))
collection = client_db.get_collection(name=COLLECTION_NAME)

logger.info(
    "ChromaDB path: %s | Collection: %s | Records: %d",
    CHROMA_PATH, COLLECTION_NAME, collection.count()
)

all_ids = collection.get(include=[])["ids"]
gas_ids = [
    item for item in all_ids
    if item.startswith("ethereum_gas_explainer")
]

logger.info("Gas-specific records: %s", gas_ids)

# Diagnose whether gas-specific records have stored embeddings.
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


def ethereum_rag(question):
    if not isinstance(question, str) or not question.strip():
        raise ValueError('Question must not be empty.')

    logger.info('Processing question: %s', question)

    try:
        embedding_response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=[question]
        )
        query_embedding = embedding_response.data[0].embedding

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=10
        )

        logger.info(
            "Top 10 retrieval results: %s",
            list(zip(results["ids"][0], results["distances"][0]))
        )

        sources = []
        for i, chunk_id in enumerate(results['ids'][0][:TOP_K]):
            distance = results['distances'][0][i]

            if distance <= DISTANCE_THRESHOLD:
                sources.append({
                    'id': chunk_id,
                    'text': results['documents'][0][i],
                    'distance': distance
                })

        if not sources:
            logger.info('No relevant documents found.')
            return {
                'answer': 'The available documents do not provide sufficient information.',
                'sources': []
            }

        context = '\n\n'.join(
            f"Source: {item['id']}\n{item['text']}"
            for item in sources
        )

        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    'role': 'system',
                    'content': (
                        'Answer using only the supplied context. '
                        'Do not introduce unsupported facts. '
                        'If information is unavailable, clearly say so.'
                    )
                },
                {
                    'role': 'user',
                    'content': f'Context:\n{context}\n\nQuestion: {question}'
                }
            ],
            temperature=0
        )

        answer = response.choices[0].message.content.strip()
        logger.info(
            'Answer generated successfully. Sources: %d',
            len(sources)
        )

        return {'answer': answer, 'sources': sources}

    except Exception:
        logger.exception('RAG processing failed.')
        raise
