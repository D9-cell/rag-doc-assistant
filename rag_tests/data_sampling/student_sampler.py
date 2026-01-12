from typing import List, Dict, Any
from rag_tests.db.db_client import get_db_client


def generate_student_questions(max_samples: int = 5) -> List[Dict[str, Any]]:
    """Generate questions from real student data."""
    db = get_db_client()
    questions = []
    
    try:
        students = db.fetch_all_students(limit=max_samples)
        
        for student in students:
            user_id = student["user_id"]
            
            # Check for fines
            fines = db.fetch_fine_for_user(user_id)
            if fines:
                fine = fines[0]  # Get the first (most recent) fine
                questions.append({
                    "id": f"student_fine_{user_id}",
                    "query": f"Why do I have a fine of ₹{fine['amount']}?",
                    "role": "student",
                    "user_id": user_id,
                    "intent": "explain_fine",
                    "expected_keywords": ["fine", "overdue", str(fine['amount'])],
                    "expected_properties": {
                        "mentions_fine_amount": True,
                        "mentions_book": True,
                        "has_explanation": True
                    },
                    "critical": True,
                    "entity_data": {
                        "fine_id": fine["id"],
                        "fine_amount": fine["amount"],
                        "book_title": fine["book_title"]
                    }
                })
            
            # Check for active borrows
            borrows = db.fetch_active_borrow_for_user(user_id)
            if borrows:
                borrow = borrows[0]  # Get the first active borrow
                questions.append({
                    "id": f"student_renew_{user_id}",
                    "query": f"Can I renew the book '{borrow['book_title']}'?",
                    "role": "student",
                    "user_id": user_id,
                    "intent": "explain_renewal",
                    "expected_keywords": ["renew", "renewal", borrow['book_title']],
                    "expected_properties": {
                        "mentions_renewal_status": True,
                        "mentions_book": True
                    },
                    "critical": True,
                    "entity_data": {
                        "borrow_id": borrow["id"],
                        "book_title": borrow["book_title"],
                        "due_date": str(borrow["due_date"])
                    }
                })
                
                questions.append({
                    "id": f"student_history_{user_id}",
                    "query": "What is my borrowing history?",
                    "role": "student",
                    "user_id": user_id,
                    "intent": "summarize_history",
                    "expected_keywords": ["history", "borrow"],
                    "expected_properties": {
                        "mentions_borrows": True
                    },
                    "critical": False,
                    "entity_data": {
                        "user_id": user_id
                    }
                })
    except Exception as e:
        print(f"Warning: Failed to generate student questions: {e}")
    
    return questions
