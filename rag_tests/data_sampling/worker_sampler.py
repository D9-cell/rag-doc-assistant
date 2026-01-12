from typing import List, Dict, Any
from rag_tests.db.db_client import get_db_client


def generate_worker_questions(max_samples: int = 3) -> List[Dict[str, Any]]:
    """Generate operational questions for library workers."""
    db = get_db_client()
    questions = []
    
    try:
        worker = db.fetch_random_library_worker()
        if not worker:
            return questions
        
        user_id = worker["user_id"]
        
        # Question about overdue books
        overdue = db.fetch_overdue_borrow()
        if overdue:
            questions.append({
                "id": f"worker_overdue_{user_id}",
                "query": f"Why is '{overdue['book_title']}' overdue?",
                "role": "library_worker",
                "user_id": user_id,
                "intent": "question_answer",
                "expected_keywords": ["overdue", "book"],
                "expected_properties": {
                    "mentions_book": True
                },
                "critical": False,
                "entity_data": {
                    "book_id": overdue["id"],  # borrow transaction id
                    "book_title": overdue["book_title"],
                    "user_id": overdue["user_id"],
                    "due_date": overdue["due_date"]
                }
            })
        
        # Question about fine patterns
        questions.append({
            "id": f"worker_fines_{user_id}",
            "query": "Which books cause the most fines?",
            "role": "library_worker",
            "user_id": user_id,
            "intent": "question_answer",
            "expected_keywords": ["fine", "book"],
            "expected_properties": {
                "mentions_fines": True
            },
            "critical": False,
            "entity_data": {}
        })
        
        # General operational question
        questions.append({
            "id": f"worker_summary_{user_id}",
            "query": "What are the current overdue items?",
            "role": "library_worker",
            "user_id": user_id,
            "intent": "question_answer",
            "expected_keywords": ["overdue"],
            "expected_properties": {
                "mentions_overdue": True
            },
            "critical": False,
            "entity_data": {}
        })
    except Exception as e:
        print(f"Warning: Failed to generate worker questions: {e}")
    
    return questions
