# Experiment 11 — Building an End-to-End RAG Application

## 11.1 Introduction and Environment Preparation

### Objective

The objective of this experiment was to build an end-to-end Retrieval-Augmented Generation (RAG) application by integrating the persistent ChromaDB vector database developed in Experiment 10 with an LLM-based answer-generation component.

The application was designed to retrieve relevant documents, generate context-grounded answers, handle questions that cannot be answered from the available documents, and evaluate answer quality.

### Environment

- Python running in the project virtual environment.
- ChromaDB 1.5.9.
- OpenAI-compatible API client.
- Embedding model: text-embedding-3-small.
- Generation model: gemini-2.5-flash-lite.
- Persistent vector database: vector_db/chroma.
- Collection: ethereum_documents.

The existing ChromaDB collection was successfully reopened after a kernel restart and contained four document chunks.

## 11.2 Preparing the RAG Application

The persistent vector database from Experiment 10 was reused rather than rebuilding the collection.

The application connected to the existing collection using ChromaDB's PersistentClient. The collection was configured with no built-in embedding function because query embeddings were generated explicitly through the embedding API.

A reusable retrieval function was implemented. It accepts a question and a top_k parameter, generates an embedding for the question, and searches the persistent collection using cosine distance.

For each retrieved document, the function returns:

- Chunk ID.
- Document text.
- Metadata.
- Cosine distance.
- Similarity score, calculated as 1 minus cosine distance.

The default retrieval setting was top_k=2.
## 11.3 Building the Answer Generation Function

A reusable answer-generation function was implemented to produce responses using the retrieved documents as context.

The function combines the retrieved document texts into a context and sends them, together with the user's question, to the language model.

The initial prompt instructed the model to answer only from the supplied context and abstain when the answer was unavailable.

The generation function also records prompt tokens, completion tokens, and total token usage.

## 11.4 Combining Retrieval and Answer Generation

The retrieval and answer-generation functions were combined into a single function named rag_application().

The end-to-end workflow consists of the following steps:

1. Accept a user's question.
2. Generate an embedding for the question.
3. Retrieve the top-k relevant documents from ChromaDB.
4. Pass the retrieved documents and question to the language model.
5. Generate an answer based on the retrieved context.
6. Return the question, retrieved documents, answer, and token usage.

This integration provides a reusable RAG application interface instead of requiring retrieval and generation to be executed separately.
## 11.5 Testing the RAG Application

The application was tested using three questions covering answerable, partially answerable, and unsupported information.

### Test 1 — Ethereum Transaction Cost

**Question:** How much does it cost to execute a transaction on Ethereum?

**Retrieved documents:**

- chunk_002 — similarity: 0.5383
- chunk_001 — similarity: 0.4431

**Initial answer:** The information is unavailable.

The initial answer was considered partially correct. Although the context did not provide an exact transaction cost, it contained useful information about gas fees and the factors affecting gas consumption.

### Test 2 — Gas Consumption

**Question:** What determines the amount of gas consumed by an Ethereum transaction?

**Retrieved documents:**

- chunk_002 — similarity: 0.5766
- chunk_001 — similarity: 0.3677

**Answer:** The amount of gas consumed depends on the computational complexity of the operation.

The answer was consistent with the retrieved context.

### Test 3 — Ethereum Founder

**Question:** Who founded Ethereum?

**Retrieved documents:**

- chunk_001 — similarity: 0.4635
- chunk_003 — similarity: 0.4160

**Answer:** The information is unavailable.

The application correctly abstained because the retrieved context did not contain the requested information.
## 11.6 Evaluating the RAG Application

The initial evaluation used three test questions.

| Test | Initial assessment |
|---|---|
| Test 1 — Transaction cost | Partially correct |
| Test 2 — Gas consumption | Correct |
| Test 3 — Ethereum founder | Correct |

Two out of three answers were fully correct, resulting in an initial answer accuracy of 66.67%.

The evaluation identified a limitation in the initial answer-generation prompt: it encouraged the model to abstain when an exact answer was unavailable, even when the context contained useful partial information.

## 11.7 Improving Answer Generation

The answer-generation prompt was revised to make the model more informative while preserving factual grounding.

The improved instructions required the model to:

1. Provide all relevant information supported by the context.
2. Explicitly identify specific details that are unavailable.
3. Avoid inventing facts, figures, or explanations.
4. Distinguish available information from missing information.

Test 1 was repeated using the revised prompt.

**Improved answer:**

> Gas fees are payments required to execute transactions and smart contracts on Ethereum. The amount of gas consumed, and therefore the cost, depends on the computational complexity of the operation. The specific cost to execute a transaction is not provided in the context.

The revised answer included the useful information available in the retrieved documents while explicitly acknowledging that the exact transaction cost was missing.

Token usage for this improved response:

- Prompt tokens: 171
- Completion tokens: 48
- Total tokens: 219
## 11.8 Final Evaluation and Limitations

After improving the answer-generation prompt, all three test questions were evaluated again.

| Test | Final assessment |
|---|---|
| Test 1 — Transaction cost | Correct |
| Test 2 — Gas consumption | Correct |
| Test 3 — Ethereum founder | Correct |

**Final evaluation results:**

- Correct answers: 3
- Total tests: 3
- Initial answer accuracy: 66.67%
- Final answer accuracy: 100%

The revised prompt improved the observed answer accuracy from 66.67% to 100% on this test set.

### Limitations

The results should be interpreted in light of the following limitations:

1. The knowledge base contains only one short Ethereum report divided into four chunks.
2. Evaluation was based on only three test questions, so the results do not establish general RAG accuracy.
3. Similarity scores do not guarantee that retrieved documents contain all the information needed to answer a question.
4. Retrieval quality depends on document coverage, chunking, and the relevance of the query.
5. The improved prompt increased token usage for Test 1 from 129 to 219 tokens.
6. The application still needs broader testing with more documents, questions, and unsupported queries.

### Conclusion

This experiment successfully integrated persistent vector storage, semantic retrieval, and LLM-based answer generation into an end-to-end RAG application.

The application can retrieve relevant documents, generate context-grounded answers, identify missing information, and report token usage.

The prompt improvement demonstrated the importance of distinguishing between completely unavailable answers and questions for which the context provides useful partial information.

The final test set achieved 100% answer accuracy, although larger and more diverse evaluations are required to assess the system's reliability.

Experiment 11 completed.
