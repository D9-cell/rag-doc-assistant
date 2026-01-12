import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

# RAG Service Configuration
RAG_HOST = os.getenv("RAG_HOST", "0.0.0.0")
RAG_PORT = int(os.getenv("RAG_PORT", 8001))

# Initial check to warn, but don't crash yet if importing for other reasons
if not all([DB_USER, DB_PASSWORD, DB_NAME]):
    print("WARNING: Database credentials not fully set in environment variables.")

# Vector Store Settings
VECTOR_STORE_DIR = os.path.join(os.getcwd(), "app", "rag", "vector_store")
VECTOR_STORE_PATH = os.path.join(VECTOR_STORE_DIR, "chroma_db") # Using Chroma or FAISS local
