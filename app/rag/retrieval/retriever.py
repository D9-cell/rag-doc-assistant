from app.rag.ingestion.embedder import get_embedder
from app.rag.config import settings
from .rbac import get_rbac_filter
import logging
from typing import List, Optional
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

def is_authorized_for_query(role: str, user_id: Optional[int], intent: str, retrieved_docs: List[Document], query: str = "") -> bool:
    """
    Central authorization gate - determines if LLM should be called.
    
    MANDATORY RULES:
    - Empty docs = UNAUTHORIZED
    - Query asks about different user = UNAUTHORIZED  
    - Intent references restricted tables for role = UNAUTHORIZED
    - Owner_id mismatch = UNAUTHORIZED
    
    Returns: bool
    """
    # Rule 0: Check if query explicitly asks about a different user
    # This prevents inference leaks where LLM explains why data for other users isn't available
    if role not in ["admin", "library_head"]:
        # Extract potential user IDs from query
        import re
        user_id_patterns = [
            r'user[_\s]*id[_\s]*(\d+)',
            r'user[_\s]*(\d+)',
            r'student[_\s]*(\d+)',
            r'for[_\s]*(\d+)',
        ]
        
        for pattern in user_id_patterns:
            matches = re.findall(pattern, query.lower())
            for match in matches:
                queried_user_id = int(match)
                # If query asks about different user, DENY immediately
                if user_id is not None and queried_user_id != user_id:
                    return False
    
    # Rule 1: No documents = UNAUTHORIZED
    if not retrieved_docs:
        return False
    
    # Rule 2: Check if intent references restricted tables
    # Fines are restricted to admin, library_head, or own records
    restricted_intents = ["fines", "fine", "overdue_fine", "penalty"]
    if any(term in intent.lower() for term in restricted_intents):
        if role not in ["admin", "library_head"]:
            # Students/teachers can only see their own fines
            # Check if any doc has mismatched owner_id
            for doc in retrieved_docs:
                metadata = doc.metadata
                table = metadata.get("table")
                owner_id = metadata.get("owner_id")
                
                if table == "fines":
                    # If fines doc exists but owner_id doesn't match user_id = UNAUTHORIZED
                    if owner_id is None or user_id is None:
                        return False
                    if str(owner_id).strip() != str(user_id).strip():
                        return False
    
    # Rule 3: All docs must have matching owner_id for ownership-based tables
    for doc in retrieved_docs:
        metadata = doc.metadata
        table = metadata.get("table")
        owner_id = metadata.get("owner_id")
        
        # For ownership-based tables, verify owner_id match
        if table in ["borrow_transactions", "fines"]:
            if role not in ["admin", "library_head"]:
                if owner_id is None or user_id is None:
                    return False
                if str(owner_id).strip() != str(user_id).strip():
                    return False
    
    return True

def get_vector_store():
    embedder = get_embedder()
    vs = embedder.vector_store
    if not vs:
        logger.warning("Vector store is empty or not initialized.")
        return None
    return vs

def retrieve_documents(query: str, role: str, user_id: Optional[int] = None, k: int = 4) -> List[Document]:
    """
    Secure retrieval with RBAC enforcement.
    """
    vs = get_vector_store()
    if not vs:
        return []
        
    # Get RBAC filter
    rbac_filter_func = get_rbac_filter(role, user_id)
    
    # Check if vector store supports callable filter in similarity_search
    # LangChain FAISS supports `filter` which can be a dict OR a callable (in some versions/wrappers).
    # If the standard FAISS wrapper only supports dict equality, we must fetch more and filter manually (Inefficient but secure).
    # However, relying on fetch-and-filter is risky if k is small.
    # Let's try passing the callable. If it fails, we fall back to fetch-and-filter.
    
    try:
        # Attempt to pass callable - RBAC happens BEFORE similarity ranking in vector store
        # Note: langchain_community.vectorstores.faiss.FAISS implementation of similarity_search_with_score
        # iterates and calls filter(metadata).
        results = vs.similarity_search(query, k=k, filter=rbac_filter_func)
        return results
    except Exception as e:
        logger.warning(f"Vector store filter failed or not supported ({e}). Falling back to manual filtering (SLOW).")
        
        # Extended fetch with RBAC re-applied
        # Fetch 5x needed to hopefully find allowed docs
        candidates = vs.similarity_search(query, k=k*10)
        
        filtered = []
        for doc in candidates:
            # CRITICAL: Apply RBAC filter again in fallback path
            if rbac_filter_func(doc.metadata):
                filtered.append(doc)
                if len(filtered) >= k:
                    break
        
        # DENY-BY-DEFAULT: If no documents pass RBAC, return empty list
        return filtered

def get_retriever():
    """
    Legacy getter, strictly for internal verification or non-user contexts if any.
    Ideally should be deprecated in favor of secure `retrieve_documents`.
    """
    return get_vector_store().as_retriever()
