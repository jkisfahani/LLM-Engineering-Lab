# LLM Engineering Lab

## Ethereum AI Research Assistant

A practical learning project exploring Large Language Model (LLM) engineering through 20 documented experiments, from API integration and prompt engineering to Retrieval-Augmented Generation (RAG), Text-to-SQL, evaluation, and deployment.

## Project Overview

This project builds an AI-powered research assistant that answers questions about Ethereum using a local vector database and an LLM API.

The project explores:
- LLM API integration and model behavior
- Prompt engineering and structured outputs
- Text embeddings and semantic search
- ChromaDB and persistent vector storage
- Retrieval-Augmented Generation (RAG)
- Advanced retrieval and relevance filtering
- Text-to-SQL with DuckDB
- Safe SQL execution
- RAG evaluation and benchmarking
- Streamlit application development
- Logging, configuration, and error handling

## Architecture

```text
User
  |
  v
Streamlit Interface (app.py)
  |
  v
RAG Engine (rag_engine.py)
  |
  +----> Embedding API
  |
  +----> ChromaDB Vector Database
  |
  +----> LLM API
  |
  v
Answer and Retrieved Sources
```

Configuration is managed in `config.py`, while application logging is handled by `logger.py`.

## Technology Stack

- Python
- OpenAI-compatible API
- Gemini 2.5 Flash Lite
- OpenAI text-embedding-3-small
- ChromaDB
- Streamlit
- DuckDB
- Pandas and NumPy
- Scikit-learn
- Matplotlib

## Project Structure

```text
LLM_Engineering_Lab/
|-- app.py
|-- config.py
|-- logger.py
|-- rag_engine.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- documentation/
|-- notebooks/
|-- vector_db/
|   `-- chroma/
`-- README.md
```

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd LLM_Engineering_Lab
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

Create a `.env` file in the project root using `.env.example` as a template:

```text
ONE_X_AI_API_KEY=your_api_key_here
```

Never commit your `.env` file or publish your API key.

## Run the Application

From the project root, run:

```bash
streamlit run app.py
```

Open the local URL displayed by Streamlit, usually `http://localhost:8501`.

## RAG Workflow

1. The application receives a user's question.
2. The embedding model converts the question into a vector.
3. ChromaDB retrieves the three most relevant document chunks.
4. Results are filtered using a cosine-distance threshold of 0.50.
5. The LLM generates an answer using the retrieved context.
6. The interface displays the answer and its source documents.

If no sufficiently relevant source is found, the application returns an insufficient-information response.

## Evaluation Results

The 50-question benchmark produced the following results:

| Metric | Result |
|---|---:|
| Benchmark questions | 50 |
| Answerable questions | 35 |
| Unanswerable questions | 15 |
| Answer coverage | 100% |
| Abstention accuracy | 100% |
| Average LLM latency | 0.4513 seconds |
| Total LLM tokens | 4,630 |

Abstention accuracy was assessed through manual semantic review. These results describe a small experimental benchmark, not a general guarantee of answer accuracy.

## Limitations

- The current Ethereum knowledge base contains only four document chunks from one source.
- The benchmark contains 50 manually reviewed questions.
- Evaluation results are preliminary and should not be generalized to larger datasets.
- The project is an experimental prototype, not a production-ready financial or blockchain advisory system.
- Local ChromaDB persistence requires additional configuration for deployment platforms with ephemeral storage.

## Documentation

Detailed experiment reports are available in the `documentation/` directory. The Jupyter notebook containing the experiments is in `notebooks/`.

## Security

API credentials are loaded from environment variables. The `.env` file, virtual environment, logs, and temporary files are excluded through `.gitignore`.

## License

No license has been specified yet.
