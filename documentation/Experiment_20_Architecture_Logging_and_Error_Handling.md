# Experiment 20 — Architecture, Logging and Error Handling

## 1. Objective

The objective of this experiment was to improve the software architecture and reliability of the Ethereum AI Research Assistant.

The original Streamlit application combined several responsibilities in a relatively simple implementation. This experiment reorganized the application into separate modules, centralized configuration, introduced structured logging, and added input validation and exception handling.

## 2. Application Architecture

The application was reorganized into four main Python modules:

| Module | Responsibility |
|---|---|
| `app.py` | Streamlit user interface |
| `config.py` | Application configuration and environment variables |
| `logger.py` | Logging configuration |
| `rag_engine.py` | RAG processing and API communication |

This separation establishes clearer boundaries between the user interface, application logic, configuration, and operational monitoring.

## 3. Configuration Management

The `config.py` module centralizes the application's configuration.

| Setting | Value |
|---|---|
| API endpoint | `https://1xai.ir/v1` |
| Language model | `gemini-2.5-flash-lite` |
| Embedding model | `text-embedding-3-small` |
| ChromaDB collection | `ethereum_documents` |
| Retrieval top-K | 3 |
| Cosine-distance threshold | 0.50 |
| API timeout | 30 seconds |

The API key is loaded from the `ONE_X_AI_API_KEY` environment variable through `python-dotenv`.

The configuration module defines the project directory and persistent ChromaDB path relative to the project location.

A validation check raises a `ValueError` if the API key is missing.

## 4. Logging Implementation

The `logger.py` module configures Python's built-in logging framework.

The logging configuration includes:
- INFO logging level.
- Timestamped log entries.
- Severity level and logger name.
- File and console output.
- UTF-8 encoding for the log file.

The log file is stored at:

`logs/application.log`

The logging format is:

`%(asctime)s | %(levelname)s | %(name)s | %(message)s`

The application records important events such as:
- Incoming questions.
- Embedding and LLM API activity.
- Successful answer generation.
- Retrieved source counts.
- Processing failures.

The logging configuration creates the log directory automatically when required.

## 5. RAG Engine Refactoring

The main RAG functionality was moved into `rag_engine.py`.

The module initializes:
- The OpenAI-compatible API client.
- The persistent ChromaDB client.
- The `ethereum_documents` collection.

The main function remains `ethereum_rag(question)`.

Its processing stages are:
1. Validate the input question.
2. Record the incoming request.
3. Generate the question embedding.
4. Retrieve the top three documents from ChromaDB.
5. Filter documents using the configured distance threshold.
6. Return an insufficient-information response if no relevant documents remain.
7. Construct the context for the language model.
8. Generate the answer.
9. Record successful processing.
10. Return the answer and source information.

Exceptions occurring during RAG processing are logged with `logger.exception()` and re-raised so that the calling interface can handle them.

## 6. Streamlit Interface Refactoring

The `app.py` module was simplified.

Instead of implementing the entire RAG workflow, it imports `ethereum_rag` from `rag_engine.py` and uses the shared application logger.

Its responsibilities are limited to:
- Configuring the Streamlit page.
- Receiving the user's question.
- Calling the RAG engine.
- Displaying the generated answer.
- Displaying retrieved sources and distances.
- Showing a loading indicator during processing.
- Handling application-level exceptions.

Unexpected errors are recorded in the log, while the interface displays a general error message rather than exposing technical details to the user.

## 7. Error Handling and Input Validation

Input validation was added to the RAG function.

An empty question raises:

`ValueError: Question must not be empty.`

The RAG processing section also includes exception handling that records the exception details and re-raises the error.

The Streamlit interface catches unexpected exceptions and displays a user-friendly error message.

This provides two levels of error handling:
- RAG engine: records processing failures and preserves the exception.
- Streamlit interface: prevents technical exception details from being displayed directly to the user.

One implementation detail is that input validation occurs before the RAG processing `try` block. Therefore, an invalid empty input raises a validation error but is not recorded as a RAG processing failure.

## 8. Testing and Verification

### 8.1 Python Syntax Validation

The following modules were compiled successfully:
- `config.py`
- `logger.py`
- `rag_engine.py`
- `app.py`

All four modules passed Python syntax validation.

### 8.2 RAG Function Test

**Question:**

How do gas fees work on Ethereum?

**Generated answer:**

Gas fees are payments required to execute transactions and smart contracts on Ethereum. The amount of gas consumed depends on the computational complexity of the operation.

**Retrieved source:**

- Document chunk: `chunk_002`
- Cosine distance: approximately `0.358`

The API requests completed successfully, and the application logged successful answer generation.

### 8.3 Logging Verification

The application log file was verified at:

`logs/application.log`

The file contained entries for request processing, API activity, successful answer generation, and verification.

### 8.4 Input Validation Test

An empty question was submitted directly to the RAG function.

The function raised the expected exception:

`ValueError: Question must not be empty.`

The validation test passed.

### 8.5 Streamlit Integration Test

The refactored application was launched using:

```bash
streamlit run app.py
```

The same gas-fee question was submitted through the browser.

The application successfully returned the answer and retrieved source `chunk_002`.

This confirmed that the modular architecture continued to work through the Streamlit interface.

## 9. Results

The experiment successfully improved the application's internal organization and operational reliability.

The main achievements were:
- Separation of the application into four modules.
- Centralized configuration management.
- Environment-based API credential loading.
- File and console logging.
- Input validation.
- Exception logging and handling.
- Successful syntax validation of all modules.
- Successful RAG and Streamlit integration tests.

## 10. Limitations

The application remains an experimental prototype.

Current limitations include:
- The knowledge base contains only four document chunks from one source.
- The application has not undergone production-scale load testing.
- Logging is file-based and does not include centralized monitoring.
- API retries and advanced recovery mechanisms have not been implemented.
- Input validation currently covers empty questions but not every possible malformed input.
- The application has not yet been deployed to a public hosting environment.

These limitations should be considered before using the application in a production environment.

## 11. Conclusion

Experiment 20 successfully refactored the Ethereum AI Research Assistant into a modular application with centralized configuration, structured logging, input validation, and exception handling.

The application continued to pass its RAG and Streamlit integration tests after refactoring.

This experiment established a more maintainable software architecture and prepared the project for GitHub publication and subsequent deployment.
