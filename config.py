import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / '.env', override=True)

API_KEY = os.getenv('ONE_X_AI_API_KEY')
BASE_URL = 'https://1xai.ir/v1'
LLM_MODEL = 'gemini-2.5-flash-lite'
EMBEDDING_MODEL = 'text-embedding-3-small'

CHROMA_PATH = PROJECT_DIR / 'vector_db' / 'chroma'
COLLECTION_NAME = 'ethereum_documents'

TOP_K = 3
DISTANCE_THRESHOLD = 0.50
API_TIMEOUT = 30

if not API_KEY:
    raise ValueError('ONE_X_AI_API_KEY is missing from the .env file.')