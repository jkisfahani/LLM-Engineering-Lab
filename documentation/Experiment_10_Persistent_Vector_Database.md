# Experiment 10 — Building a Persistent Vector Database

## Objective

The objective was to build a persistent vector database using ChromaDB, store document chunks and embeddings, perform semantic searches, apply metadata filters, and integrate the database into a RAG pipeline.

---

## 10.1 — Introduction and Environment Preparation

ChromaDB version: `1.5.9`.

ChromaDB was installed and initialized successfully.

A persistent database was created at:

`E:\DataScience\LLM_Engineering_Lab\vector_db\chroma`.

The database was initialized using `chromadb.PersistentClient()`.

## 10.2 — Creating a Persistent Vector Collection

A collection named `ethereum_documents` was created using cosine distance.

The initial document count was zero.

The embedding function was disabled because the embeddings had already been generated in Experiment 9.

## 10.3 — Storing Documents, Embeddings, and Metadata

The four document chunks from Experiment 9 were reused, together with their existing embeddings.

Each record contained a unique chunk ID, document text, embedding vector, and metadata identifying the document and source.

All four chunks were stored successfully. The collection count became four.

## 10.4 — Performing Semantic Similarity Searches

The query was: `How much does it cost to execute a transaction on Ethereum?`

| Rank | Chunk ID | Cosine distance | Similarity |
|---:|---|---:|---:|
| 1 | chunk_002 | 0.461674 | 0.538326 |
| 2 | chunk_001 | 0.556839 | 0.443161 |

ChromaDB returns cosine distance rather than similarity. Similarity was calculated as `1 - cosine distance`.

The results were virtually identical to Experiment 9. Small differences were due to floating-point precision.

---

## 10.5 — Retrieving Documents Using Metadata Filters

Metadata filtering was tested using the condition `source = ethereum_report`.

All four chunks matched the filter and were returned in semantic relevance order:

- chunk_002
- chunk_001
- chunk_003
- chunk_004

This demonstrated that ChromaDB can combine metadata filtering with vector similarity search.

## 10.6 — Verifying Database Persistence

A new client connection was created using the same database path.

The existing collection was reopened successfully.

Output:

```text
Database reopened successfully!
Collection name: ethereum_documents
Stored document count: 4
```

All four documents remained accessible through the new client connection.

## 10.7 — Integrating the Vector Database into the RAG Pipeline

ChromaDB was integrated into the existing RAG workflow.

A query embedding was generated using `text-embedding-3-small`.

The two most relevant chunks were retrieved:

- chunk_002
- chunk_001

Their contents were combined into a context and passed to Gemini using the model `gemini-2.5-flash-lite`.

### Source-Grounded Answer Generation

Generated answer:

> The amount of gas consumed depends on the computational complexity of the operation.

Token usage:

| Token category | Count |
|---|---:|
| Prompt tokens | 123 |
| Completion tokens | 14 |
| Total tokens | 137 |

The generated answer was consistent with the retrieved context.

The RAG pipeline successfully used ChromaDB for retrieval and Gemini for answer generation.

## 10.8 — Verifying Persistence After Kernel Restart

The Jupyter kernel was restarted, and the database was reopened using its existing storage path.

Output after restarting the kernel:

```text
Persistence verification successful!
Collection name: ethereum_documents
Stored document count: 4
```

All four documents remained accessible after the kernel restart.

This confirmed that the database was persistent and its stored records were not dependent on the original notebook session.

---

## Conclusion

Experiment 10 successfully demonstrated how to build and use a persistent vector database with ChromaDB.

The main achievements were:

1. Installed and initialized ChromaDB.
2. Created a persistent database on the local drive.
3. Created a vector collection using cosine distance.
4. Stored four document chunks, their embeddings, and metadata.
5. Performed semantic similarity searches.
6. Applied metadata filters during retrieval.
7. Reopened the database through a new client connection.
8. Integrated ChromaDB into the RAG pipeline.
9. Generated a source-grounded answer using Gemini.
10. Verified persistence after restarting the Jupyter kernel.

## Limitations and Observations

- The experiment used only four chunks from a single short Ethereum document.
- The retrieval results demonstrate functionality, not performance at scale.
- Query and document embeddings must use compatible embedding models and dimensions.
- The database stores vectors and associated records, but does not independently guarantee that generated answers are factually correct.
- RAG answer quality still depends on chunking, retrieval relevance, context coverage, and the language model.
- Local persistence was verified, but backup and recovery procedures were not tested.

## Final Result

A working local persistent vector database was created and integrated into the existing RAG pipeline.

The experiment established the foundation for storing and retrieving larger document collections without rebuilding the vector database every time the Jupyter kernel is restarted.
