# Experiment 16 — RAG Evaluation: Precision and Recall

## 1. Objective

Evaluate the retrieval quality of the Ethereum RAG system using Precision@K, Recall@K, cosine distance thresholds, and F1 score.

The experiment uses manually labeled relevant chunks to measure whether the retriever returns the information needed to answer each question.

## 2. Evaluation dataset

The ChromaDB collection `ethereum_documents` contained four chunks from one Ethereum report:

| Chunk ID | Main subject |
|---|---|
| `chunk_001` | Ethereum platform, blockchain, smart contracts, and dApps |
| `chunk_002` | ETH transfers, gas fees, and computational complexity |
| `chunk_003` | Proof of stake, validators, staking, and smart contracts |
| `chunk_004` | Smart-contract execution and decentralized applications |

All four chunks shared the same source (`ethereum_report`) and document ID (`ethereum_report_001`).

Four evaluation questions were prepared with manually assigned relevant chunk IDs:

| Question | Relevant chunks |
|---|---|
| What is Ethereum and what does it support? | `chunk_001` |
| How do gas fees work on Ethereum? | `chunk_002` |
| How does Ethereum proof of stake work? | `chunk_003` |
| How do smart contracts execute and support decentralized applications? | `chunk_003`, `chunk_004` |

## 3. Embedding compatibility

The first retrieval attempt used `query_texts`. ChromaDB attempted to download its default ONNX embedding model, but the download failed with a timeout.

Inspection showed that the collection already contained four stored embeddings with 1536 dimensions. These had originally been generated with `text-embedding-3-small`.

To maintain embedding compatibility, query embeddings were generated using the same model and passed to ChromaDB through `query_embeddings`. This resolved the issue without changing the stored collection.

## 4. Initial retrieval results

The retriever returned the top two chunks for each question.

| Question | Relevant chunks | Retrieved chunks |
|---|---|---|
| Q1 | `chunk_001` | `chunk_001`, `chunk_003` |
| Q2 | `chunk_002` | `chunk_002`, `chunk_003` |
| Q3 | `chunk_003` | `chunk_003`, `chunk_001` |
| Q4 | `chunk_003`, `chunk_004` | `chunk_004`, `chunk_001` |

## 5. Precision@2 and Recall@2

For each question:

- Precision@K = relevant retrieved chunks / total retrieved chunks.
- Recall@K = relevant retrieved chunks / total relevant chunks.

Results:

| Question | Precision@2 | Recall@2 |
|---|---:|---:|
| Q1 | 0.50 | 1.00 |
| Q2 | 0.50 | 1.00 |
| Q3 | 0.50 | 1.00 |
| Q4 | 0.50 | 0.50 |
| **Mean** | **0.500** | **0.875** |

The retriever found all relevant chunks for the first three questions. For Q4, it found one of the two relevant chunks.

## 6. Top-K comparison

The experiment compared retrieval depths of K = 1, 2, 3, and 4.

| K | Mean Precision | Mean Recall |
|---:|---:|---:|
| 1 | 1.000 | 0.875 |
| 2 | 0.500 | 0.875 |
| 3 | 0.417 | 1.000 |
| 4 | 0.312 | 1.000 |

Increasing K improved recall to 1.0 at K=3, but reduced precision because additional irrelevant chunks were retrieved.

K=1 gave the highest precision, while K=3 retrieved all relevant chunks in this small evaluation set.

## 7. Cosine-distance inspection

The top-three results were inspected for each question. ChromaDB uses cosine distance here; a lower distance indicates greater similarity.

| Question | Retrieved chunk | Distance | Relevance |
|---|---|---:|---|
| Q1 | `chunk_001` | 0.3710 | Relevant |
| Q1 | `chunk_003` | 0.4987 | Not relevant |
| Q1 | `chunk_002` | 0.5636 | Not relevant |
| Q2 | `chunk_002` | 0.3580 | Relevant |
| Q2 | `chunk_003` | 0.6295 | Not relevant |
| Q2 | `chunk_001` | 0.6344 | Not relevant |
| Q3 | `chunk_003` | 0.3491 | Relevant |
| Q3 | `chunk_001` | 0.6201 | Not relevant |
| Q3 | `chunk_002` | 0.6566 | Not relevant |
| Q4 | `chunk_004` | 0.3000 | Relevant |
| Q4 | `chunk_001` | 0.4332 | Not relevant |
| Q4 | `chunk_003` | 0.5881 | Relevant |

For Q4, `chunk_003` was ranked third. This explains why retrieving only two chunks missed part of the relevant information.

## 8. Distance-threshold evaluation

A maximum cosine-distance threshold was applied to the top-three retrieved chunks. Chunks with distance less than or equal to the threshold were retained.

| Maximum distance | Mean Precision | Mean Recall |
|---:|---:|---:|
| 0.40 | 1.000 | 0.875 |
| 0.45 | 0.875 | 0.875 |
| 0.50 | 0.750 | 0.875 |
| 0.55 | 0.750 | 0.875 |
| 0.60 | 0.750 | 1.000 |

A stricter threshold improved precision but could exclude relevant chunks. A more permissive threshold achieved full recall but also retained irrelevant results.

## 9. F1-score comparison

F1 was calculated for each question from its precision and recall, then averaged across the four questions.

| Maximum distance | Mean F1 |
|---:|---:|
| 0.40 | 0.917 |
| 0.45 | 0.875 |
| 0.50 | 0.792 |
| 0.55 | 0.792 |
| 0.60 | 0.825 |

The threshold of 0.40 produced the highest mean F1 score in this experiment.

## 10. Findings and provisional configuration

The best observed F1 score was obtained with:

- Top-K = 3
- Maximum cosine distance = 0.40

This is a provisional experimental setting, not a production recommendation. It favors precision and achieved the highest mean F1, but it did not retrieve every relevant chunk. If full recall is essential for this test set, a threshold of 0.60 achieved recall of 1.00, with lower precision.

## 11. Limitations

The results must be interpreted cautiously:

1. The evaluation contains only four questions.
2. The collection contains only four chunks from one source.
3. Relevant chunk labels were assigned manually.
4. The thresholds were tested on the same small dataset used to compare them.
5. The results are not statistically representative and should not be generalized to larger RAG systems.

A more reliable evaluation requires a larger and more diverse document collection, more evaluation questions, and carefully reviewed relevance labels.

## 12. Conclusion

Experiment 16 introduced a basic quantitative evaluation process for RAG retrieval. Precision, recall, cosine-distance filtering, and F1 scores were used to compare retrieval settings.

The experiment showed the trade-off between retrieving all relevant information and avoiding irrelevant chunks. The provisional configuration was Top-K=3 with a maximum cosine distance of 0.40, based on the highest mean F1 score in this limited test.

**Experiment 16 is complete. The next experiment is Experiment 17 — Answer Correctness and Groundedness.**
