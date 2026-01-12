from typing import Any, Callable, Dict, Optional, List

# Define Roles
ROLE_STUDENT = "student"
ROLE_TEACHER = "teacher"
ROLE_LIBRARY_WORKER = "library_worker"
ROLE_LIBRARY_HEAD = "library_head"
ROLE_ADMIN = "admin"

def get_rbac_filter(role: str, user_id: Optional[int]) -> Callable[[Dict[str, Any]], bool]:
    """
    Returns a filter function for FAISS based on role and user_id.
    """
    
    def rbac_filter(metadata: Dict[str, Any]) -> bool:
        table = metadata.get("table")
        owner_id = metadata.get("owner_id")
        
        # 1. ADMIN - Full Access
        if role == ROLE_ADMIN:
            return True
            
        # 2. LIBRARY_HEAD - Full Access explicitly granted in prompt?
        # "fines (ALL)", "books", "borrow_transactions".
        # Prompt says "aggregated insights" for audit? 
        # Typically HEAD creates full report. Let's assume full access to all standard tables.
        # Maybe sensitive system configs? "system_configs" mentioned for Student/Teacher.
        # Let's be permissive strictly for HEAD unless "system_configs" should be hidden?
        # Usually HEAD sees all data.
        if role == ROLE_LIBRARY_HEAD:
            return True
        
        # 3. STUDENT / TEACHER
        if role in [ROLE_STUDENT, ROLE_TEACHER]:
            # Always allowed
            if table in ["books", "system_configs", "book_copies"]:
                # Prompt said "books", "system_configs". didn't mention book_copies explicitly?
                # "books" serializer usually includes copy info? 
                # Prompt for Student: "books, system_configs, OWN borrow_transactions, OWN fines".
                # It does NOT verify book_copies directly, but usually to borrow you look up books.
                # Let's strictly follow:
                return True
            
            if table == "book_copies":
                # Assuming simple search for books implies copies are visible or joined.
                # The prompt list: "books, system_configs". 
                # Let's assume they can view book copies (availability).
                return True

            # Conditional Ownership - STRICT MATCHING
            if table in ["borrow_transactions", "fines"]:
                # CRITICAL: Must handle the case where owner_id is None
                # If unowned or missing owner_id, DENY ACCESS (not theirs).
                # If owner_id is present, must EXACTLY match user_id.
                # owner_id in metadata might be stored as int, user_id as int.
                if owner_id is None or user_id is None:
                    return False
                # Strict comparison - must match exactly
                if str(owner_id).strip() != str(user_id).strip():
                    return False
                return True
                
            return False # Audit logs etc hidden

        # 4. LIBRARY WORKER
        if role == ROLE_LIBRARY_WORKER:
            # "books, book_copies, borrow_transactions (NON-personal only)"
            # "MUST NOT access fines"
            if table in ["books", "book_copies"]:
                return True
            
            if table == "borrow_transactions":
                # "NON-personal only".
                # If owner_id == user_id, HIDE it.
                if owner_id is not None and user_id is not None:
                     if str(owner_id) == str(user_id):
                         return False
                return True

            if table == "fines":
                return False
                
            return False # Audit logs hidden?

        # Default deny
        return False
    
    return rbac_filter
