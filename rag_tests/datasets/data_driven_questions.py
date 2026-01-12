from typing import List, Dict, Any
import json
from pathlib import Path
from rag_tests.data_sampling.student_sampler import generate_student_questions
from rag_tests.data_sampling.teacher_sampler import generate_teacher_questions
from rag_tests.data_sampling.worker_sampler import generate_worker_questions
from rag_tests.data_sampling.admin_sampler import generate_admin_questions
from rag_tests.data_sampling.rbac_negative_sampler import generate_rbac_negative_questions
from rag_tests.utils.json_sanitizer import sanitize_for_json


def generate_data_driven_questions(persist: bool = False) -> Dict[str, List[Dict[str, Any]]]:
    """Generate all data-driven test questions from real database data.
    
    Args:
        persist: If True, save questions to JSON file for deterministic reuse
    """
    
    print("\n[DATA SAMPLING] Generating data-driven questions from library_db...")
    
    questions = {
        "student": [],
        "teacher": [],
        "worker": [],
        "admin": [],
        "rbac_negative": []
    }
    
    try:
        questions["student"] = generate_student_questions(max_samples=5)
        print(f"  - Generated {len(questions['student'])} student questions")
    except Exception as e:
        print(f"  - Failed to generate student questions: {e}")
    
    try:
        questions["teacher"] = generate_teacher_questions(max_samples=3)
        print(f"  - Generated {len(questions['teacher'])} teacher questions")
    except Exception as e:
        print(f"  - Failed to generate teacher questions: {e}")
    
    try:
        questions["worker"] = generate_worker_questions(max_samples=3)
        print(f"  - Generated {len(questions['worker'])} worker questions")
    except Exception as e:
        print(f"  - Failed to generate worker questions: {e}")
    
    try:
        questions["admin"] = generate_admin_questions(max_samples=3)
        print(f"  - Generated {len(questions['admin'])} admin questions")
    except Exception as e:
        print(f"  - Failed to generate admin questions: {e}")
    
    try:
        questions["rbac_negative"] = generate_rbac_negative_questions(max_samples=5)
        print(f"  - Generated {len(questions['rbac_negative'])} RBAC negative questions")
    except Exception as e:
        print(f"  - Failed to generate RBAC negative questions: {e}")
    
    total = sum(len(q) for q in questions.values())
    print(f"[DATA SAMPLING] Total data-driven questions: {total}")
    
    # Persist to file if requested
    if persist:
        persist_file = Path(__file__).parent.parent / "results" / "data_driven_questions.json"
        persist_file.parent.mkdir(exist_ok=True)
        
        # Flatten for easier processing
        flattened = []
        for category, items in questions.items():
            for item in items:
                item_copy = item.copy()
                item_copy["category"] = category
                flattened.append(item_copy)
        
        # Sanitize entire payload before JSON serialization
        payload = {
            "metadata": {
                "total_questions": total,
                "categories": {k: len(v) for k, v in questions.items()}
            },
            "questions": flattened
        }
        sanitized_payload = sanitize_for_json(payload)
        
        with open(persist_file, 'w') as f:
            json.dump(sanitized_payload, f, indent=2)
        
        print(f"[DATA SAMPLING] Persisted {total} questions to {persist_file}")
    
    print()
    return questions


def load_data_driven_questions() -> Dict[str, List[Dict[str, Any]]]:
    """Load persisted data-driven questions from JSON file."""
    persist_file = Path(__file__).parent.parent / "results" / "data_driven_questions.json"
    
    if not persist_file.exists():
        raise FileNotFoundError(
            f"Persisted questions file not found: {persist_file}\n"
            f"Run verification first to generate data-driven questions."
        )
    
    with open(persist_file, 'r') as f:
        data = json.load(f)
    
    # Reconstruct the original format
    questions = {
        "student": [],
        "teacher": [],
        "worker": [],
        "admin": [],
        "rbac_negative": []
    }
    
    for item in data["questions"]:
        category = item.pop("category")
        questions[category].append(item)
    
    total = sum(len(q) for q in questions.values())
    print(f"[DATA SAMPLING] Loaded {total} persisted data-driven questions")
    
    return questions
