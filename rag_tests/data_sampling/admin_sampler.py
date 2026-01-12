from typing import List, Dict, Any
from rag_tests.db.db_client import get_db_client


def generate_admin_questions(max_samples: int = 3) -> List[Dict[str, Any]]:
    """Generate governance and admin questions."""
    db = get_db_client()
    questions = []
    
    try:
        # Admin questions don't need specific user context
        questions.append({
            "id": "admin_fine_revenue",
            "query": "What is the total fine revenue this month?",
            "role": "admin",
            "user_id": 1,
            "intent": "question_answer",
            "expected_keywords": ["fine", "revenue"],
            "expected_properties": {
                "mentions_fines": True
            },
            "critical": False,
            "entity_data": {}
        })
        
        questions.append({
            "id": "admin_policy_violations",
            "query": "Which policies have the most violations?",
            "role": "admin",
            "user_id": 1,
            "intent": "question_answer",
            "expected_keywords": ["policy", "violation"],
            "expected_properties": {
                "mentions_policies": True
            },
            "critical": False,
            "entity_data": {}
        })
        
        questions.append({
            "id": "admin_audit_summary",
            "query": "Summarize recent audit activity",
            "role": "admin",
            "user_id": 1,
            "intent": "question_answer",
            "expected_keywords": ["audit"],
            "expected_properties": {
                "mentions_audit": True
            },
            "critical": False,
            "entity_data": {}
        })
    except Exception as e:
        print(f"Warning: Failed to generate admin questions: {e}")
    
    return questions
