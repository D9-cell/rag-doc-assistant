from typing import Dict, Any, List
from rag_tests.client.rag_client import RAGClient


class HealthCheckResult:
    def __init__(self, name: str, passed: bool, message: str):
        self.name = name
        self.passed = passed
        self.message = message


def run_health_checks(client: RAGClient) -> List[HealthCheckResult]:
    """Run all health checks."""
    results = []
    
    # Test 1: Health endpoint
    health_result = client.health()
    results.append(HealthCheckResult(
        name="Health Endpoint",
        passed=health_result["success"] and health_result["status_code"] == 200,
        message=f"Status: {health_result['status_code']}, Response: {health_result.get('response', health_result.get('error'))}"
    ))
    
    # Test 2: Ready endpoint
    ready_result = client.ready()
    results.append(HealthCheckResult(
        name="Ready Endpoint",
        passed=ready_result["success"] and ready_result["status_code"] == 200,
        message=f"Status: {ready_result['status_code']}, Response: {ready_result.get('response', ready_result.get('error'))}"
    ))
    
    return results
