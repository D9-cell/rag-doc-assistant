from typing import List, Dict, Any
from rag_tests.db.db_client import get_db_client


def generate_teacher_questions(max_samples: int = 3) -> List[Dict[str, Any]]:
    """Generate questions from real teacher data."""
    db = get_db_client()
    questions = []
    
    try:
        teacher = db.fetch_random_teacher()
        if not teacher:
            return questions
        
        user_id = teacher["user_id"]
        
        # Check for active borrows
        borrows = db.fetch_active_borrow_for_user(user_id)
        if borrows:
            borrow = borrows[0]  # Get the first active borrow
            questions.append({
                "id": f"teacher_renew_{user_id}",
                "query": f"Why can't I renew '{borrow['book_title']}'?",
                "role": "teacher",
                "user_id": user_id,
                "intent": "explain_renewal",
                "expected_keywords": ["renew", "renewal", borrow['book_title']],
                "expected_properties": {
                    "mentions_renewal_status": True
                },
                "critical": False,
                "entity_data": {
                    "borrow_id": borrow["borrow_id"],
                    "book_title": borrow["title"]
                }
            })
        
        # General history question
        questions.append({
            "id": f"teacher_history_{user_id}",
            "query": "Show my borrowing summary",
            "role": "teacher",
            "user_id": user_id,
            "intent": "summarize_history",
            "expected_keywords": ["borrow", "history"],
            "expected_properties": {
                "mentions_borrows": True
            },
            "critical": False,
            "entity_data": {
                "user_id": user_id
            }
        })
        
        # Check for fines
        fine = db.fetch_fine_for_user(user_id)
        if fine:
            questions.append({
                "id": f"teacher_fine_{user_id}",
                "query": "Why do I have outstanding fines?",
                "role": "teacher",
                "user_id": user_id,
                "intent": "explain_fine",
                "expected_keywords": ["fine"],
                "expected_properties": {
                    "mentions_fine": True
                },
                "critical": False,
                "entity_data": {
                    "fine_id": fine["fine_id"],
                    "fine_amount": fine["fine_amount"]
                }
            })
    except Exception as e:
        print(f"Warning: Failed to generate teacher questions: {e}")
    
    return questions
