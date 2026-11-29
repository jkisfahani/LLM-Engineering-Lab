import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / '.env', override=True)

API_KEY = os.getenv('ONE_X_AI_API_KEY')

if not API_KEY:
    try:
        import streamlit as st
        API_KEY = st.secrets.get('ONE_X_AI_API_KEY')
    except Exception as exc:
        raise RuntimeError(
            f"Streamlit secrets could not be read: {type(exc).__name__}: {exc}"
        ) from exc

BASE_URL = 'https://1xai.ir/v1'
LLM_MODEL = 'gemini-2.5-flash-lite'
EMBEDDING_MODEL = 'text-embedding-3-small'

# Use the newly rebuilt ChromaDB database
CHROMA_PATH = PROJECT_DIR / 'vector_db' / 'chroma_clean'
COLLECTION_NAME = 'ethereum_documents'

TOP_K = 3
DISTANCE_THRESHOLD = 0.75
API_TIMEOUT = 30

if not API_KEY:
    raise ValueError(
        'ONE_X_AI_API_KEY is missing from environment variables or Streamlit secrets.'
    )