# Experiment 8 — Embeddings and Semantic Search

## 1. Objectives

The objectives of this experiment were to:

- Understand text vectorization.
- Explore TF-IDF and its limitations.
- Generate semantic embeddings using an API.
- Calculate cosine similarity.
- Build a basic semantic search engine.
- Implement a basic Retrieval-Augmented Generation (RAG) pipeline.
- Test how the system handles missing information.

## 2. TF-IDF and Text Similarity

We started with three Ethereum-related documents and used
TfidfVectorizer from scikit-learn.

Vocabulary size: 16
Vector matrix shape: (3, 16)

TF-IDF represents documents using word-based numerical weights.

### Cosine similarity result

[[1. 0. 0.]
 [0. 1. 0.]
 [0. 0. 1.]]

All pairwise similarity scores were zero because the documents
had no overlapping vocabulary.

### Testing synonyms

Sentences:

- A person purchases a car.
- Someone buys an automobile.

TF-IDF similarity: 0.0

This demonstrated that TF-IDF measures lexical overlap rather
than understanding semantic meaning.

## 3. Semantic Embeddings

Provider: 1xAi
Model: text-embedding-3-small
Dimensions: 1536

We generated embeddings for the two sentences above.

Number of embeddings: 2
Dimensions per embedding: 1536
Input tokens: 11

### Semantic similarity

[[1.0000, 0.8431],
 [0.8431, 1.0000]]

Similarity score: 0.8431

The embedding model identified a strong semantic relationship
despite the different vocabulary.

## 4. Comparing Related and Unrelated Sentences

Three sentences were tested:

1. A person purchases a car.
2. Someone buys an automobile.
3. The weather is sunny and warm today.

Embedding dimensions: 1536
Input tokens: 19

### Similarity matrix

[[1.0000, 0.8431, 0.0917],
 [0.8431, 1.0000, 0.0992],
 [0.0917, 0.0992, 1.0000]]

The first two sentences were strongly related.
The weather sentence had low similarity with both.

## 5. Building a Semantic Search Engine

We created five Ethereum-related documents:

1. Ethereum and decentralized applications.
2. Gas fees and transaction processing.
3. Ethereum wallets.
4. Validators and proof of stake.
5. Ethereum transactions and smart contracts.

All five documents were embedded.

Number of embeddings: 5
Dimensions per embedding: 1536
Input tokens: 76

### Search query

"How much does it cost to execute a transaction on Ethereum?"

Query embedding dimensions: 1536
Query input tokens: 12

### Ranked search results

| Rank | Document | Similarity |
|---|---|---:|
| 1 | Gas fees | 0.5975 |
| 2 | Transactions and smart contracts | 0.5492 |
| 3 | Ethereum wallets | 0.3724 |
| 4 | Ethereum platform | 0.3637 |
| 5 | Validators | 0.2601 |

The search engine correctly ranked the gas-fee document first.

### Best retrieved document

"Gas fees are payments made by users to process transactions
and execute smart contracts on Ethereum."

Similarity score: 0.5975

## 6. Basic RAG Pipeline

We passed the retrieved document to Gemini Flash Lite as
context and asked it to answer the original question.

Model: gemini-2.5-flash-lite

The generated answer was:

"Gas fees are payments made by users to process transactions
and execute smart contracts on Ethereum."

### Token usage

| Metric | Tokens |
|---|---:|
| Prompt | 72 |
| Completion | 17 |
| Total | 89 |

The model generated an answer based on the retrieved context.

## 7. Testing Missing Information

We tested the question:

"Who founded Ethereum?"

The most relevant retrieved document described Ethereum as
a blockchain platform supporting smart contracts and
decentralized applications.

Similarity score: 0.4538

The retrieved document did not contain information about
Ethereum's founders.

The LLM response was:

"The provided context does not contain information about
who founded Ethereum."

### Token usage

| Metric | Tokens |
|---|---:|
| Prompt | 63 |
| Completion | 12 |
| Total | 75 |

The system correctly acknowledged that the supplied context
was insufficient.

This was one successful test, not proof that the system
will never hallucinate.

## 8. Top-3 Retrieval

For the original gas-fee question, we retrieved the three
highest-ranked documents:

| Rank | Similarity |
|---|---:|
| 1 | 0.5975 |
| 2 | 0.5492 |
| 3 | 0.3724 |

Retrieving multiple documents provides additional context,
but may also introduce less relevant information and increase
the LLM prompt size.

## 9. Technical Concepts Learned

### TF-IDF
A sparse, word-based representation that reflects word
frequency and inverse document frequency.

### Semantic embeddings
Dense numerical representations of text. Each sentence
was represented by a vector with 1536 dimensions.

### Cosine similarity
A measure of the angular similarity between two vectors.

### Semantic search
Retrieving documents by comparing the embedding of a query
with embeddings of stored documents.

### Retrieval-Augmented Generation (RAG)
A workflow in which relevant documents are retrieved and
provided to an LLM as context for generating an answer.

## 10. Engineering Observations and Limitations

- TF-IDF cannot reliably recognize synonyms.
- Embedding similarity is not a probability or a guarantee
  of factual correctness.
- A semantically related document may not contain the
  information needed to answer a question.
- Retrieval quality affects the quality of RAG responses.
- Increasing the number of retrieved documents can increase
  prompt tokens and introduce irrelevant context.
- A system should be tested for insufficient context and
  unsupported answers.
- Similarity thresholds require evaluation on representative
  data rather than arbitrary assumptions.

## 11. Conclusion

This experiment progressed from basic TF-IDF vectorization
to semantic embeddings, semantic search, and a basic RAG
pipeline.

The resulting implementation can:

1. Convert documents into embeddings.
2. Convert natural-language queries into embeddings.
3. Rank documents using cosine similarity.
4. Retrieve relevant text.
5. Pass retrieved context to an LLM.
6. Test whether the LLM acknowledges missing information.

This provides the foundation for building a more robust
RAG application in Experiment 9.
