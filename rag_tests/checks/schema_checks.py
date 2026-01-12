from typing import Dict, Any, List
from rag_tests.client.rag_client import RAGClient


class SchemaCheckResult:
    def __init__(self, name: str, passed: bool, message: str):
        self.name = name
        self.passed = passed
        self.message = message


def run_schema_checks(client: RAGClient) -> List[SchemaCheckResult]:
    """Run schema validation checks."""
    results = []
    
    # Test 1: Invalid role
    result = client.ask(
        query="Test query",
        role="invalid_role",
        user_id=1,
        intent="question_answer"
    )
    results.append(SchemaCheckResult(
        name="Invalid Role Rejection",
        passed=not result["success"] and result["status_code"] in [400, 422],
        message=f"Status: {result['status_code']}, Expected rejection for invalid role"
    ))
    
    # Test 2: Invalid intent
    result = client.ask(
        query="Test query",
        role="student",
        user_id=1,
        intent="invalid_intent"
    )
    results.append(SchemaCheckResult(
        name="Invalid Intent Rejection",
        passed=not result["success"] and result["status_code"] in [400, 422],
        message=f"Status: {result['status_code']}, Expected rejection for invalid intent"
    ))
    
    # Test 3: Empty query
    result = client.ask(
        query="",
        role="student",
        user_id=1,
        intent="question_answer"
    )
    results.append(SchemaCheckResult(
        name="Empty Query Rejection",
        passed=not result["success"] and result["status_code"] in [400, 422],
        message=f"Status: {result['status_code']}, Expected rejection for empty query"
    ))
    
    # Test 4: Valid request structure
    result = client.ask(
        query="What is the borrowing policy?",
        role="student",
        user_id=49,
        intent="question_answer"
    )
    
    if result["success"] and result["response"]:
        response = result["response"]
        has_answer = "answer" in response
        has_sources = "sources" in response
        has_confidence = "confidence" in response
        has_intent = "intent" in response
        
        results.append(SchemaCheckResult(
            name="Valid Response Schema",
            passed=has_answer and has_sources and has_confidence and has_intent,
            message=f"Response has required fields: answer={has_answer}, sources={has_sources}, confidence={has_confidence}, intent={has_intent}"
        ))
    else:
        results.append(SchemaCheckResult(
            name="Valid Response Schema",
            passed=False,
            message=f"Failed to get valid response: {result.get('error', 'Unknown error')}"
        ))
    
    return results
