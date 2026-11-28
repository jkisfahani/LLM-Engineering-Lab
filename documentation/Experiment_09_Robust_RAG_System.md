# Experiment 09 — Building a Robust RAG System

## 9.1 — Document Chunking

### 9.1.1 — Character-Based Chunking
Implemented character-based chunking to divide document text
into smaller pieces suitable for embedding and retrieval.

### 9.1.2 — Sentence-Based Splitting
Split the document into 11 complete sentences.

### 9.1.3 — Grouping Sentences into Chunks
Grouped sentences with a maximum target size of 250 characters.

Results:
- Number of chunks: 4
- Chunk lengths: 180, 233, 217, and 164 characters.
- Sentence boundaries were preserved.

## 9.2 — Metadata and Document Management

### 9.2.1 — Adding Document IDs and Metadata

Created metadata for each chunk:
- chunk_id
- document_id
- source
- text

Document ID: ethereum_report_001

### 9.2.2 — Organizing the Chunk Collection

Converted the chunk records into a pandas DataFrame.

Shape: (4, 4)

Columns:
- chunk_id
- document_id
- source
- text

## 9.3 — Top-K Retrieval and Relevance Filtering

### 9.3.1 — Generating Chunk Embeddings

Embedding model: text-embedding-3-small

Results:
- Number of embeddings: 4
- Embedding dimensions: 1536
- Input tokens: 133

### 9.3.2 — Retrieving the Top-K Chunks

Query:
"How much does it cost to execute a transaction on Ethereum?"

Method: Cosine similarity

Top-K: 2

Results:
| Rank | Chunk | Similarity |
|---|---|---:|
| 1 | chunk_002 | 0.538327 |
| 2 | chunk_001 | 0.443162 |

### 9.3.3 — Inspecting Retrieved Content

Inspected the complete text of the two retrieved chunks.

Chunk 002 contained the relevant information about gas fees
and computational complexity.

### 9.3.4 — Applying a Relevance Threshold

Similarity threshold: 0.45

Results:
- Retrieved chunks: 2
- Relevant chunks: 1
- Retained chunk: chunk_002

## 9.4 — Source-Grounded Answer Generation

### 9.4.1 — Building the Context

Prepared the context from the retrieved chunk.

Context length: 233 characters.

### 9.4.2 — Generating Answers from Retrieved Sources

LLM: Gemini 2.5 Flash-Lite

Generated answer:

"The cost to execute a transaction on Ethereum depends on
the amount of gas consumed, which in turn depends on the
computational complexity of the operation."

Token usage:
- Prompt: 102
- Completion: 28
- Total: 130

### 9.4.3 — Handling Missing Information

Test question:
"Who founded Ethereum?"

The retrieval system returned chunk_001, which did not
contain information about Ethereum's founders.

Gemini response:
"The information is unavailable."

Token usage:
- Prompt: 82
- Completion: 5
- Total: 87

This demonstrated the ability to identify missing information
in the retrieved context.

## 9.5 — Evaluation and Testing

### 9.5.1 — Testing Retrieval Accuracy

Three test questions were evaluated.

| Question | Expected | Retrieved | Similarity | Correct |
|---|---|---|---:|---|
| What determines Ethereum gas consumption? | chunk_002 | chunk_002 | 0.536162 | Yes |
| How does Ethereum secure its network? | chunk_003 | chunk_003 | 0.552446 | Yes |
| What are smart contracts? | chunk_004 | chunk_004 | 0.532205 | Yes |

#### Calculating Retrieval Accuracy

Accuracy = (3 / 3) × 100 = 100%

This result applies only to the three test questions.

### 9.5.2 — Testing Answer Grounding

Prepared three question-context pairs and evaluated
Gemini-generated answers against their retrieved sources.

Gemini's assessments:

| Test | Gemini assessment |
|---|---|
| Gas consumption | Fully supported |
| Network security | Fully supported |
| Smart contracts | Fully supported |

Manual verification:

| Test | Manual assessment | Gemini correct? |
|---|---|---|
| Gas consumption | Fully supported | Yes |
| Network security | Fully supported | Yes |
| Smart contracts | Partially supported | No |

Important finding:

For Test 3, the retrieved context (chunk_004) explained
how smart contracts execute and how decentralized
applications use them.

However, the definition of smart contracts as programs
deployed on Ethereum appeared in chunk_003, which was
not included in the retrieved context.

Gemini incorrectly classified its answer as fully supported.

Manual classification accuracy: 2/3 = 66.7%

Gemini token usage:
- Prompt: 262
- Completion: 275
- Total: 537

### 9.5.3 — Reviewing Limitations

1. Document Chunking
   - Character-based chunking can split sentences.
   - Sentence-based chunking preserves sentence boundaries.
   - Sentence grouping does not guarantee semantic coherence.
   - Chunk size and overlap influence retrieval quality.

2. Embeddings and Retrieval
   - Embeddings enable semantic comparison.
   - Cosine similarity ranks retrieved chunks.
   - Top-K retrieval can return weakly relevant results.
   - Similarity thresholds require experimentation.

3. Answer Generation
   - Answers can be generated from retrieved context.
   - Missing information can be identified.
   - Hallucination prevention is not guaranteed.

4. Grounding Evaluation
   - LLM evaluators can incorrectly classify unsupported claims.
   - Manual verification remains important.
   - Source-grounding evaluation needs more test cases.

5. Dataset Limitations
   - One short document.
   - Four chunks.
   - Three retrieval evaluation questions.
   - Three grounding evaluation questions.

The experiment demonstrates the mechanics of a basic
RAG pipeline but does not establish production-level
retrieval or answer quality.

## Final Conclusion

Experiment 09 implemented a basic Retrieval-Augmented
Generation pipeline using:

- Python
- pandas
- scikit-learn
- text-embedding-3-small
- Gemini 2.5 Flash-Lite

The experiment covered document chunking, metadata,
embeddings, semantic retrieval, relevance filtering,
context preparation, answer generation, and evaluation.

Key experimental results:
- 4 document chunks
- 1536-dimensional embeddings
- 100% retrieval accuracy on the three test questions
- 66.7% manually verified grounding classification accuracy

The experiment highlighted the importance of semantic
chunking, retrieval quality, and independent verification
of LLM-generated answers.

## Next Experiment

Experiment 10 — Building a Persistent Vector Database.