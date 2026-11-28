# Experiment 12 — Advanced RAG: Improving Retrieval Quality

## 12.1 Introduction and Environment Preparation

The objective of this experiment was to improve the retrieval stage of the Retrieval-Augmented Generation (RAG) system developed in Experiment 11.

The experiment investigated retrieval depth, similarity thresholds, metadata filtering, and LLM-based reranking. It also integrated the retrieval improvements with answer generation and evaluated the resulting application.

The existing ChromaDB collection and API client were reused.

**Environment:**
- Python running in the project virtual environment.
- ChromaDB 1.5.9.
- Persistent collection: `ethereum_documents`.
- Embedding model: `text-embedding-3-small`.
- Answer and reranking model: `gemini-2.5-flash-lite`.

## 12.2 Inspecting the Existing Documents

The persistent ChromaDB collection contained four chunks from the Ethereum report.

| Chunk ID | Content summary | Characters |
|---|---|---:|
| chunk_001 | Ethereum platform and transactions | 180 |
| chunk_002 | ETH transfers and gas fees | 233 |
| chunk_003 | Proof of stake, validators, and smart contracts | 217 |
| chunk_004 | Smart contract execution and decentralized applications | 164 |

Each chunk included `chunk_id`, `document_id`, and `source` metadata. All four chunks belonged to the same document and source.

The experiment reused this existing chunk structure rather than conducting a separate comparison of chunking strategies.

## 12.3 Establishing the Retrieval Baseline

Four test questions were used to examine the baseline retrieval performance. Each query retrieved all four chunks, ranked by cosine similarity.

| Question | First-ranked chunk | Similarity |
|---|---|---:|
| What are Ethereum transactions? | chunk_001 | 0.6130 |
| What determines Ethereum gas fees? | chunk_002 | 0.5853 |
| How do validators contribute to network security? | chunk_003 | 0.5274 |
| How do smart contracts work? | chunk_004 | 0.5334 |

The results show that the most relevant chunk was ranked first for each test question. However, the smart contract question required information from more than one chunk, demonstrating that retrieving only the highest-ranked result may omit relevant details.

## 12.4 Evaluating Retrieval Depth (Top-K)

The number of retrieved chunks (Top-K) was varied to examine its effect on the completeness and relevance of the retrieved context.

| Top-K | Retrieved chunks |
|---:|---|
| 1 | chunk_004 |
| 2 | chunk_004, chunk_003 |
| 3 | chunk_004, chunk_003, chunk_002 |
| 4 | chunk_004, chunk_003, chunk_002, chunk_001 |

With Top-K = 1, the system retrieved information about automatic smart contract execution but missed the definition of smart contracts.

With Top-K = 2, it retrieved both the definition in chunk_003 and the execution explanation in chunk_004. This provided the best balance between completeness and relevance for this question.

Increasing Top-K to 3 or 4 introduced additional information that was not directly relevant to the question.

**Conclusion:** Top-K = 2 was suitable for this test question. However, the optimal value depends on the question and the document collection.

## 12.5 Testing Similarity Thresholds

A similarity threshold was introduced to exclude retrieved chunks whose similarity scores were below a specified value.

The experiment used the question: "How do smart contracts work?"

| Similarity threshold | Retained chunks |
|---:|---|
| 0.45 | chunk_004, chunk_003, chunk_002, chunk_001 |
| 0.48 | chunk_004, chunk_003 |
| 0.50 | chunk_004 |

At a threshold of 0.45, all four chunks were retained. Increasing the threshold to 0.48 excluded the less relevant chunks while preserving both the definition and execution explanation.

At 0.50, chunk_003 was excluded, resulting in the loss of the smart contract definition.

**Conclusion:** A threshold of 0.48 provided a useful balance for this particular question and dataset. It should not be considered a universal threshold; different datasets and queries may require different values.

## 12.6 Testing Metadata Filtering

Metadata filtering was tested using two conditions:

1. `where={"source": "ethereum_report"}`
2. `where={"document_id": "ethereum_report_001"}`

Both filters returned all four chunks because the entire collection contained chunks from the same source and document.

The test confirmed that ChromaDB metadata filtering worked correctly. However, its practical effectiveness could not be evaluated with this collection because there were no alternative sources or documents to exclude.

**Conclusion:** Metadata filtering is useful for narrowing retrieval to selected documents or sources, but a more diverse collection is needed to evaluate its benefits.

## 12.7 Testing Document Reranking

LLM-based reranking was tested using Gemini `gemini-2.5-flash-lite`.

The four retrieved chunks were provided to the model with the question:

> How do smart contracts work?

The model returned the following ranking:

`chunk_004 → chunk_003 → chunk_002 → chunk_001`

This was identical to the original similarity-based ranking.

The reranking operation consumed 256 tokens. No improvement in ranking was observed in this test.

**Conclusion:** Reranking was successfully tested, but this particular example did not demonstrate an improvement. A larger and more diverse evaluation dataset would be needed to assess its effectiveness.

## 12.8 Comparing Retrieval Strategies

The experiments demonstrated different ways to control retrieval quality:

| Technique | Observation |
|---|---|
| Baseline similarity search | Ranked the most relevant chunk first in the four test questions. |
| Top-K selection | Top-K = 2 provided sufficient context for the smart contract question. |
| Similarity threshold | A threshold of 0.48 retained the two relevant chunks in that test. |
| Metadata filtering | Worked correctly, but all chunks shared the same metadata values. |
| LLM-based reranking | Reproduced the original ranking without improvement in the test. |

These techniques address different aspects of retrieval. Top-K controls the number of candidates, similarity thresholds exclude lower-scoring results, metadata filters restrict the search scope, and reranking can reorder candidates based on their relevance to the question.

The results also show that no single retrieval setting is optimal for every question.

## 12.9 Building the Advanced Retrieval Function

The `advanced_retrieve()` function combined semantic similarity search with a configurable similarity threshold.

Its main operations were:

1. Generate an embedding for the user's question using `text-embedding-3-small`.
2. Retrieve the requested number of candidate chunks from ChromaDB.
3. Convert ChromaDB cosine distances into similarity scores using `1 - distance`.
4. Retain only chunks whose similarity scores meet or exceed the configured threshold.
5. Return the retained chunks with their IDs, text, metadata, and similarity scores.

The function used the following default parameters:

- `top_k = 4`
- `similarity_threshold = 0.48`

The threshold was selected based on the earlier experiment with the smart contract question. It is an experimental setting rather than a generally optimal value.

The function returned two chunks for the question "How do smart contracts work?":

| Chunk ID | Similarity |
|---|---:|
| chunk_004 | 0.5334 |
| chunk_003 | 0.4979 |

This preserved both the execution explanation and the definition of smart contracts.

## 12.10 Testing Advanced Retrieval

The advanced retrieval function was tested with three questions.

| Question | Retrieved chunks | Result |
|---|---|---|
| How do smart contracts work? | chunk_004 (0.5334), chunk_003 (0.4979) | Relevant context retrieved |
| What determines Ethereum gas fees? | chunk_002 (0.5853) | Relevant context retrieved |
| Who founded Ethereum? | None | Correctly rejected as insufficiently supported |

The results demonstrated that the similarity threshold retained relevant context for the first two questions and prevented answer generation when no chunk met the threshold for the third question.

## 12.11 Comparing Answer-Generation Prompts

The retrieved context for the smart contract question was used to compare three answer-generation approaches.

| Approach | Prompt tokens | Completion tokens | Total tokens |
|---|---:|---:|---:|
| Experiment 11 improved prompt | 159 | 23 | 182 |
| Complete-answer prompt | 168 | 56 | 224 |
| Relevant-answer prompt | 185 | 29 | 214 |

The first approach omitted the definition of smart contracts. The second included the definition but also introduced unrelated information about validators and proof of stake.

The third approach was selected because it included the relevant definition and execution mechanism while excluding unrelated information.

## 12.12 Improving Answer Completeness and Relevance

The selected `generate_relevant_answer()` function instructed the language model to:

1. Include relevant definitions and explanations.
2. Combine related information from different retrieved chunks.
3. Include important details needed to answer the question.
4. Exclude information unrelated to the question.
5. Clearly identify details unavailable in the supplied context.
6. Avoid inventing facts or unsupported explanations.
7. Produce concise but complete answers.

For the question "How do smart contracts work?", the selected function generated the following answer:

> Smart contracts are programs deployed on Ethereum that execute automatically when predefined conditions are satisfied. Decentralized applications use these contracts to provide services without centralized control.

This answer included both the definition and the execution mechanism without adding unrelated information.

## 12.13 Building the Advanced RAG Application

The `advanced_rag_application()` function integrated advanced retrieval with answer generation.

Its workflow was:

1. Receive a user question.
2. Retrieve candidate chunks using `advanced_retrieve()`.
3. Apply the similarity threshold.
4. If no chunks remain, return an unavailable-information response without calling the language model.
5. Otherwise, pass the retrieved context to `generate_relevant_answer()`.
6. Return the question, retrieved documents, generated answer, and token usage.

This integration combined retrieval filtering and grounded answer generation in a single application function.

## 12.14 Testing the Integrated Application

The integrated application was tested with three questions.

| Question | Retrieved context | Result | Token usage |
|---|---|---|---:|
| How do smart contracts work? | chunk_004, chunk_003 | Relevant and complete answer | 214 |
| What determines Ethereum gas fees? | chunk_002 | Correct explanation | 198 |
| Who founded Ethereum? | No chunks retained | Correct abstention | 0 |

For the gas-fee question, the application explained that gas consumption depends on the computational complexity of the operation and that gas fees are payments required to execute transactions and smart contracts.

For the Ethereum founder question, the application returned "The information is unavailable." No answer-generation tokens were consumed because no chunks passed the retrieval threshold.

## 12.15 Final Evaluation

The three functional tests were manually assessed as follows:

| Test | Assessment |
|---|---|
| Smart contracts | Correct |
| Gas fees | Correct |
| Ethereum founder | Correct abstention |

Successful tests: 3

Total tests: 3

Functional test success rate: 100.0%

All three test cases produced the expected behavior. This result applies only to the small test set and should not be interpreted as a general measure of RAG accuracy.

## 12.16 Limitations and Future Improvements

Several limitations should be considered when interpreting the results:

- The collection contained only four chunks from one document.
- Metadata filtering could not be evaluated across multiple sources or documents.
- Reranking did not improve the ranking in the single test performed.
- The similarity threshold of 0.48 was selected using a small number of examples and may not generalize to other questions or datasets.
- A separate comparison of chunking strategies was not performed.
- The final functional evaluation used only three questions.

Future improvements could include testing a larger and more diverse document collection, comparing chunking strategies, evaluating metadata filters across multiple sources, testing alternative similarity thresholds, and assessing reranking with a larger set of retrieval candidates.

## 12.17 Conclusion

This experiment extended the RAG application developed in Experiment 11 by introducing threshold-based retrieval, testing metadata filtering and LLM-based reranking, and improving answer-generation instructions.

The advanced retrieval function retained relevant chunks for the tested questions and rejected unsupported questions when no sufficiently similar context was available. The improved answer-generation prompt produced concise answers that combined relevant information while avoiding unrelated details.

The integrated application passed all three functional tests, including a correct abstention when the requested information was absent from the document collection.

The experiment demonstrated how retrieval controls and answer-generation improvements can work together to produce more relevant and grounded RAG responses.
