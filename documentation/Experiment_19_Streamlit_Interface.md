# Experiment 19 — Streamlit Interface

## 1. Objective

The objective of this experiment was to develop a simple web-based interface for the Ethereum AI Research Assistant using Streamlit.

The interface allows users to submit natural-language questions about Ethereum and receive answers generated through a Retrieval-Augmented Generation (RAG) pipeline.

## 2. Technology Stack

- Python
- Streamlit 1.67.0
- OpenAI Python client
- ChromaDB 1.5.9
- Gemini 2.5 Flash Lite through the 1xai.ir OpenAI-compatible API
- text-embedding-3-small
- python-dotenv

## 3. System Configuration

API endpoint: `https://1xai.ir/v1`

| Component | Model |
|---|---|
| Language model | gemini-2.5-flash-lite |
| Embedding model | text-embedding-3-small |

The ChromaDB collection is named `ethereum_documents` and uses persistent local storage in `vector_db/chroma`.

API credentials are loaded from the `.env` file rather than embedded in the application code.

## 4. RAG Application Workflow

1. The user enters a question through the Streamlit interface.
2. The question is converted into a vector using the embedding API.
3. ChromaDB retrieves the three most relevant document chunks.
4. Retrieved documents are filtered using a cosine-distance threshold of 0.50.
5. If no sufficiently relevant documents are found, the application returns an insufficient-information response.
6. Otherwise, the retrieved content is passed to the language model as context.
7. The language model generates an answer based on the available context.
8. The interface displays the answer and its supporting source documents.

## 5. RAG Function

The main application function was `ethereum_rag(question)`.

Its responsibilities included:
- Generating question embeddings.
- Retrieving relevant documents from ChromaDB.
- Applying the relevance threshold.
- Constructing the context supplied to the language model.
- Generating a context-grounded response.
- Returning the answer together with source information.

The function returned the answer and retrieved source documents, including their similarity distances.

## 6. Streamlit Interface

The interface was implemented in `app.py`.

Its main elements included:
- Application title and introductory text.
- A text input field for questions.
- A submission button.
- A loading indicator while processing.
- An answer display area.
- A source-document section showing retrieved chunks and their distances.

The interface was intentionally kept simple to make the research assistant easy to use.

## 7. Testing and Results

The application was launched locally using:

```bash
streamlit run app.py
```

Streamlit provided the local application address:

`http://localhost:8501`

**Test question:**

How do gas fees work on Ethereum, and what determines the amount of gas consumed?

**Generated answer:**

Gas fees are payments required to execute transactions and smart contracts on Ethereum. The amount of gas consumed depends on the computational complexity of the operation.

**Retrieved source:**

- Document chunk: `chunk_002`
- Cosine distance: approximately `0.358`

The generated answer was consistent with the retrieved source content. Browser testing confirmed that the interface, retrieval process, and LLM response generation worked together successfully.

## 8. Results

The experiment successfully demonstrated that the existing RAG system could be integrated into a functional web interface.

The application provided:
- Interactive question submission.
- Semantic retrieval through ChromaDB.
- Relevance-based filtering.
- Context-grounded answer generation.
- Source-document visibility.
- Local execution through Streamlit.

## 9. Limitations

The experiment used a small experimental knowledge base containing four document chunks from a single Ethereum-related source.

Consequently:
- The range of questions the assistant can answer is limited.
- Retrieval quality depends on the available source documents.
- The relevance threshold was selected through earlier experiments and may require further tuning.
- The application was tested locally rather than under production conditions.
- Configuration, logging, and error handling had not yet been fully separated into dedicated modules.

These limitations were addressed in part by the subsequent architectural improvements in Experiment 20.

## 10. Conclusion

Experiment 19 successfully converted the notebook-based Ethereum RAG workflow into an interactive Streamlit application.

Users could submit natural-language questions, receive context-grounded answers, and inspect the retrieved source documents.

This experiment established the user-facing application layer and provided the foundation for the architectural improvements, logging, and error handling implemented in Experiment 20.
