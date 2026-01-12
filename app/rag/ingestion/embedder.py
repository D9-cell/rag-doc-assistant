from langchain_community.vectorstores import FAISS
from langchain_mistralai import MistralAIEmbeddings
import os
from app.rag.config import settings
import logging
import threading

logger = logging.getLogger(__name__)

# Thread-safe singleton pattern
_embedder_instance = None
_embedder_lock = threading.Lock()

class Embedder:
    def __init__(self):
        try:
            if not settings.MISTRAL_API_KEY:
                raise ValueError("MISTRAL_API_KEY is not set in environment or settings.")
                
            self.embeddings = MistralAIEmbeddings(
                model="mistral-embed",
                api_key=settings.MISTRAL_API_KEY
            )
        except Exception as e:
            logger.error(f"Failed to load embeddings model: {e}")
            raise

        self.vector_store_path = settings.VECTOR_STORE_PATH
        self.vector_store = self._load_or_create()
        self._lock = threading.Lock()  # Lock for thread-safe operations

    def _load_or_create(self):
        if os.path.exists(self.vector_store_path):
            try:
                # Needed for recent versions of langchain/faiss
                return FAISS.load_local(
                    self.vector_store_path, 
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                logger.warning(f"Could not load existing vector store: {e}. Starting fresh.")
                return None
        return None

    def add_documents(self, documents):
        if not documents:
            return
        
        with self._lock:  # Thread-safe document addition
            logger.info(f"Embedding {len(documents)} documents...")
            
            # Batching for safe API usage
            BATCH_SIZE = 50
            total_batches = (len(documents) + BATCH_SIZE - 1) // BATCH_SIZE
            
            for i in range(0, len(documents), BATCH_SIZE):
                batch = documents[i:i + BATCH_SIZE]
                logger.info(f"  Embedding batch {i//BATCH_SIZE + 1}/{total_batches} ({len(batch)} docs)...")
                
                if self.vector_store is None:
                    self.vector_store = FAISS.from_documents(batch, self.embeddings)
                else:
                    self.vector_store.add_documents(batch)
                
            # Persist once after all batches
            if not os.path.exists(self.vector_store_path):
                os.makedirs(self.vector_store_path, exist_ok=True)
                
            self.vector_store.save_local(self.vector_store_path)
            logger.info("Vector store saved.")

def get_embedder():
    """Thread-safe singleton getter for Embedder."""
    global _embedder_instance
    if _embedder_instance is None:
        with _embedder_lock:
            if _embedder_instance is None:
                _embedder_instance = Embedder()
    return _embedder_instance
