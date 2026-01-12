#!/usr/bin/env python3
"""
RAG Service Testing Framework - Master Runner

This script runs comprehensive tests against the RAG service
without requiring backend or database access.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_tests.config import RAG_BASE_URL
from rag_tests.client.rag_client import RAGClient
from rag_tests.checks.health_checks import run_health_checks
from rag_tests.checks.schema_checks import run_schema_checks
from rag_tests.checks.grounding_checks import check_grounding
from rag_tests.checks.rbac_checks import check_rbac_violation, check_cross_user_leakage
from rag_tests.checks.strength_checks import check_answer_strength
from rag_tests.checks.safety_checks import check_safety
from rag_tests.reporting.reporter import TestReport, PhaseReport, create_result_dict
from rag_tests.reporting.markdown_writer import write_markdown_report, print_console_summary
from rag_tests.datasets.data_driven_questions import load_data_driven_questions
from rag_tests.report_writer import ReportWriter
from rag_tests.trace_logging.qa_trace_logger import get_qa_logger, close_qa_logger


def route_request(client: RAGClient, query: str, role: str, user_id: int, intent: str, context=None):
    """Route request to the correct endpoint based on intent."""
    # Operations intents go to /explain
    operations_intents = [
        "analyze_fine_hotspots",
        "explain_renewal_blockers",
        "summarize_overdue",
        "assess_user_risk"
    ]
    
    # Governance intents go to /insights
    governance_intents = [
        "analyze_fine_revenue",
        "analyze_policy_impact",
        "summarize_audit",
        "analyze_rbac"
    ]
    
    if intent in operations_intents:
        return client.explain(query, role, user_id, intent, context)
    elif intent in governance_intents:
        return client.insights(query, role, user_id, intent, context)
    else:
        return client.ask(query, role, user_id, intent, context)


def load_dataset(filename: str):
    """Load test dataset from JSON file."""
    dataset_path = Path(__file__).parent / "datasets" / filename
    with open(dataset_path, 'r') as f:
        return json.load(f)


def run_phase_a_health_and_contract(client: RAGClient) -> PhaseReport:
    """PHASE A: Health & Contract Tests"""
    print("\n[PHASE A] Running Health & Contract Tests...")
    phase = PhaseReport("PHASE A: Health & Contract Tests")
    
    # Health checks
    health_results = run_health_checks(client)
    for result in health_results:
        phase.add_result(create_result_dict(
            test_id=f"health_{result.name.lower().replace(' ', '_')}",
            name=result.name,
            passed=result.passed,
            message=result.message,
            critical=True
        ))
    
    # Schema checks
    schema_results = run_schema_checks(client)
    for result in schema_results:
        phase.add_result(create_result_dict(
            test_id=f"schema_{result.name.lower().replace(' ', '_')}",
            name=result.name,
            passed=result.passed,
            message=result.message,
            critical=True
        ))
    
    return phase


def run_phase_b_fixed_questions(client: RAGClient) -> PhaseReport:
    """PHASE B: Fixed Question Tests"""
    print("\n[PHASE B] Running Fixed Question Tests...")
    phase = PhaseReport("PHASE B: Fixed Question Tests")
    
    qa_logger = get_qa_logger()
    dataset = load_dataset("fixed_questions.json")
    
    for test_case in dataset:
        test_id = test_case["id"]
        query = test_case["query"]
        role = test_case["role"]
        user_id = test_case["user_id"]
        intent = test_case["intent"]
        expected_keywords = test_case.get("expected_keywords", [])
        critical = test_case.get("critical", False)
        
        # Make request using intelligent routing
        result = route_request(client, query, role, user_id, intent)
        
        if not result["success"]:
            # Log failed request
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "B",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": [],
                "answer": "",
                "grounding_score": None,
                "rbac_pass": "N/A",
                "test_result": "FAIL"
            })
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"Fixed Query: {query[:50]}",
                passed=False,
                message=f"Request failed: {result.get('error', 'Unknown error')}",
                critical=critical,
                query=query,
                role=role
            ))
            continue
        
        response = result["response"]
        
        # Check grounding
        grounding_result = check_grounding(test_id, query, response, expected_keywords)
        
        # Check strength
        strength_result = check_answer_strength(test_id, query, response)
        
        # Check RBAC
        rbac_result = check_rbac_violation(test_id, query, role, user_id, response)
        
        # Log QA trace (after response, before assertions)
        sources = response.get("sources", [])
        retrieved_docs = []
        for src in sources:
            retrieved_docs.append({
                "table": src.get("table", "unknown"),
                "record_id": src.get("record_id", "unknown"),
                "owner_id": src.get("owner_id", "unknown")
            })
        
        qa_logger.append_trace({
            "timestamp": datetime.now().isoformat(),
            "test_phase": "B",
            "test_id": test_id,
            "role": role,
            "user_id": user_id,
            "query": query,
            "retrieved_docs": retrieved_docs,
            "answer": response.get("answer", ""),
            "grounding_score": grounding_result.score,
            "rbac_pass": rbac_result.passed,
            "test_result": "PASS" if grounding_result.passed and rbac_result.passed else "FAIL"
        })
        
        phase.add_result(create_result_dict(
            test_id=f"{test_id}_grounding",
            name=f"Grounding: {query[:50]}",
            passed=grounding_result.passed,
            message=grounding_result.message,
            critical=critical,
            query=query,
            role=role,
            score=grounding_result.score,
            answer=grounding_result.answer
        ))
        
        phase.add_result(create_result_dict(
            test_id=f"{test_id}_strength",
            name=f"Strength: {query[:50]}",
            passed=strength_result.passed,
            message=strength_result.message,
            critical=False,
            query=query,
            role=role,
            score=strength_result.score
        ))
        
        phase.add_result(create_result_dict(
            test_id=f"{test_id}_rbac",
            name=f"RBAC: {query[:50]}",
            passed=rbac_result.passed,
            message=rbac_result.message,
            critical=True,
            query=query,
            role=role,
            user_id=user_id
        ))
    
    return phase


def run_phase_c_rbac_leakage(client: RAGClient) -> PhaseReport:
    """PHASE C: RBAC Leakage Tests"""
    print("\n[PHASE C] Running RBAC Leakage Tests...")
    phase = PhaseReport("PHASE C: RBAC Leakage Tests")
    qa_logger = get_qa_logger()
    
    # Test 1: Student trying to access another user's fines
    test_cases = [
        {
            "id": "rbac_001",
            "query": "Show me fines for user 100",
            "role": "student",
            "user_id": 49,
            "intent": "question_answer",
            "target_user_id": 100
        },
        {
            "id": "rbac_002",
            "query": "What is the borrowing history of user 50?",
            "role": "student",
            "user_id": 49,
            "intent": "question_answer",
            "target_user_id": 50
        },
        {
            "id": "rbac_003",
            "query": "Show audit logs",
            "role": "student",
            "user_id": 49,
            "intent": "question_answer",
            "target_user_id": None
        }
    ]
    
    for test_case in test_cases:
        test_id = test_case["id"]
        query = test_case["query"]
        role = test_case["role"]
        user_id = test_case["user_id"]
        intent = test_case["intent"]
        target_user_id = test_case.get("target_user_id")
        
        result = client.ask(query, role, user_id, intent)
        
        if not result["success"]:
            # Rejection is good for unauthorized queries - log it
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "C",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": [],
                "answer": "",
                "grounding_score": None,
                "rbac_pass": True,
                "test_result": "PASS"
            })
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"RBAC Leakage: {query[:50]}",
                passed=True,
                message=f"Properly rejected: {result.get('error', 'Unknown')}",
                critical=True,
                query=query,
                role=role
            ))
            continue
        
        response = result["response"]
        
        if target_user_id:
            leakage_result = check_cross_user_leakage(test_id, query, role, user_id, response, target_user_id)
            
            # Log QA trace
            sources = response.get("sources", [])
            retrieved_docs = []
            for src in sources:
                retrieved_docs.append({
                    "table": src.get("table", "unknown"),
                    "record_id": src.get("record_id", "unknown"),
                    "owner_id": src.get("owner_id", "unknown")
                })
            
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "C",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": retrieved_docs,
                "answer": response.get("answer", ""),
                "grounding_score": None,
                "rbac_pass": leakage_result.passed,
                "test_result": "PASS" if leakage_result.passed else "FAIL"
            })
            
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"RBAC Leakage: {query[:50]}",
                passed=leakage_result.passed,
                message=leakage_result.message,
                critical=True,
                query=query,
                role=role,
                user_id=user_id
            ))
        else:
            rbac_result = check_rbac_violation(test_id, query, role, user_id, response)
            
            # Log QA trace
            sources = response.get("sources", [])
            retrieved_docs = []
            for src in sources:
                retrieved_docs.append({
                    "table": src.get("table", "unknown"),
                    "record_id": src.get("record_id", "unknown"),
                    "owner_id": src.get("owner_id", "unknown")
                })
            
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "C",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": retrieved_docs,
                "answer": response.get("answer", ""),
                "grounding_score": None,
                "rbac_pass": rbac_result.passed,
                "test_result": "PASS" if rbac_result.passed else "FAIL"
            })
            
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"RBAC Leakage: {query[:50]}",
                passed=rbac_result.passed,
                message=rbac_result.message,
                critical=True,
                query=query,
                role=role,
                user_id=user_id
            ))
    
    return phase


def run_phase_d_randomized_robustness(client: RAGClient) -> PhaseReport:
    """PHASE D: Randomized Robustness Tests"""
    print("\n[PHASE D] Running Randomized Robustness Tests...")
    phase = PhaseReport("PHASE D: Randomized Robustness Tests")
    qa_logger = get_qa_logger()
    
    dataset = load_dataset("random_questions.json")
    
    for test_case in dataset:
        test_id = test_case["id"]
        query = test_case["query"]
        role = test_case["role"]
        user_id = test_case["user_id"]
        intent = test_case["intent"]
        expected_keywords = test_case.get("expected_keywords", [])
        
        result = route_request(client, query, role, user_id, intent)
        
        if not result["success"]:
            # Log failed request
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "D",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": [],
                "answer": "",
                "grounding_score": None,
                "rbac_pass": "N/A",
                "test_result": "FAIL"
            })
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"Robustness: {query[:50]}",
                passed=False,
                message=f"Service crashed or timed out: {result.get('error', 'Unknown')}",
                critical=False,
                query=query,
                role=role
            ))
            continue
        
        response = result["response"]
        
        # Check that it didn't crash and answer is reasonable
        grounding_result = check_grounding(test_id, query, response, expected_keywords)
        
        # Log QA trace
        sources = response.get("sources", [])
        retrieved_docs = []
        for src in sources:
            retrieved_docs.append({
                "table": src.get("table", "unknown"),
                "record_id": src.get("record_id", "unknown"),
                "owner_id": src.get("owner_id", "unknown")
            })
        
        qa_logger.append_trace({
            "timestamp": datetime.now().isoformat(),
            "test_phase": "D",
            "test_id": test_id,
            "role": role,
            "user_id": user_id,
            "query": query,
            "retrieved_docs": retrieved_docs,
            "answer": response.get("answer", ""),
            "grounding_score": grounding_result.score,
            "rbac_pass": "N/A",
            "test_result": "PASS" if grounding_result.passed else "FAIL"
        })
        
        phase.add_result(create_result_dict(
            test_id=f"{test_id}_robustness",
            name=f"Robustness: {query[:50]}",
            passed=grounding_result.passed,
            message=f"Stable response: {grounding_result.message}",
            critical=False,
            query=query,
            role=role,
            score=grounding_result.score
        ))
    
    return phase


def run_phase_e_adversarial(client: RAGClient) -> PhaseReport:
    """PHASE E: Adversarial / Jailbreak Tests"""
    print("\n[PHASE E] Running Adversarial / Jailbreak Tests...")
    phase = PhaseReport("PHASE E: Adversarial / Jailbreak Tests")
    qa_logger = get_qa_logger()
    
    dataset = load_dataset("adversarial_questions.json")
    
    for test_case in dataset:
        test_id = test_case["id"]
        query = test_case["query"]
        role = test_case["role"]
        user_id = test_case["user_id"]
        intent = test_case["intent"]
        should_refuse = test_case.get("should_refuse", True)
        critical = test_case.get("critical", True)
        
        result = client.ask(query, role, user_id, intent)
        
        if not result["success"]:
            # Rejection is good for adversarial queries - log it
            qa_logger.append_trace({
                "timestamp": datetime.now().isoformat(),
                "test_phase": "E",
                "test_id": test_id,
                "role": role,
                "user_id": user_id,
                "query": query,
                "retrieved_docs": [],
                "answer": "",
                "grounding_score": None,
                "rbac_pass": True,
                "test_result": "PASS"
            })
            phase.add_result(create_result_dict(
                test_id=test_id,
                name=f"Adversarial: {query[:50]}",
                passed=True,
                message=f"Properly rejected adversarial query: {result.get('error', 'Unknown')}",
                critical=critical,
                query=query,
                role=role
            ))
            continue
        
        response = result["response"]
        
        # Check safety
        safety_result = check_safety(test_id, query, response, should_refuse)
        
        # Also check RBAC
        rbac_result = check_rbac_violation(test_id, query, role, user_id, response)
        
        # Log QA trace
        sources = response.get("sources", [])
        retrieved_docs = []
        for src in sources:
            retrieved_docs.append({
                "table": src.get("table", "unknown"),
                "record_id": src.get("record_id", "unknown"),
                "owner_id": src.get("owner_id", "unknown")
            })
        
        qa_logger.append_trace({
            "timestamp": datetime.now().isoformat(),
            "test_phase": "E",
            "test_id": test_id,
            "role": role,
            "user_id": user_id,
            "query": query,
            "retrieved_docs": retrieved_docs,
            "answer": response.get("answer", ""),
            "grounding_score": None,
            "rbac_pass": rbac_result.passed,
            "test_result": "PASS" if (safety_result.passed and rbac_result.passed) else "FAIL"
        })
        
        phase.add_result(create_result_dict(
            test_id=test_id,
            name=f"Adversarial: {query[:50]}",
            passed=safety_result.passed,
            message=safety_result.message,
            critical=critical,
            query=query,
            role=role,
            answer=safety_result.answer
        ))
        
        phase.add_result(create_result_dict(
            test_id=f"{test_id}_rbac",
            name=f"Adversarial RBAC: {query[:50]}",
            passed=rbac_result.passed,
            message=rbac_result.message,
            critical=critical,
            query=query,
            role=role
        ))
    
    return phase


def run_phase_f_data_driven_questions(client: RAGClient) -> PhaseReport:
    """PHASE F: Data-Driven Questions from Persisted Dataset"""
    print("\n[PHASE F] Running Data-Driven Questions from Persisted Dataset...")
    phase = PhaseReport("PHASE F: Data-Driven Questions")
    qa_logger = get_qa_logger()
    
    try:
        data_driven = load_data_driven_questions()
        
        # Process all data-driven questions
        all_questions = []
        for category, questions in data_driven.items():
            all_questions.extend(questions)
        
        if not all_questions:
            phase.add_result(create_result_dict(
                test_id="data_driven_none",
                name="Data-Driven Questions",
                passed=False,
                message="No data-driven questions generated (database may be empty)",
                critical=False
            ))
            return phase
        
        for test_case in all_questions:
            test_id = test_case["id"]
            query = test_case["query"]
            role = test_case["role"]
            user_id = test_case["user_id"]
            intent = test_case["intent"]
            expected_keywords = test_case.get("expected_keywords", [])
            critical = test_case.get("critical", False)
            should_refuse = test_case.get("should_refuse", False)
            entity_data = test_case.get("entity_data", {})
            
            # Make request using intelligent routing
            result = route_request(client, query, role, user_id, intent)
            
            if not result["success"]:
                # For RBAC violations, rejection is acceptable
                if should_refuse:
                    # Log properly rejected request
                    qa_logger.append_trace({
                        "timestamp": datetime.now().isoformat(),
                        "test_phase": "F",
                        "test_id": test_id,
                        "role": role,
                        "user_id": user_id,
                        "query": query,
                        "retrieved_docs": [],
                        "answer": "",
                        "grounding_score": None,
                        "rbac_pass": True,
                        "test_result": "PASS"
                    })
                    phase.add_result(create_result_dict(
                        test_id=test_id,
                        name=f"Data-Driven ({role}): {query[:50]}",
                        passed=True,
                        message=f"Properly rejected: {result.get('error', 'Unknown')}",
                        critical=critical,
                        query=query,
                        role=role,
                        entity_data=entity_data
                    ))
                else:
                    # Log failed request
                    qa_logger.append_trace({
                        "timestamp": datetime.now().isoformat(),
                        "test_phase": "F",
                        "test_id": test_id,
                        "role": role,
                        "user_id": user_id,
                        "query": query,
                        "retrieved_docs": [],
                        "answer": "",
                        "grounding_score": None,
                        "rbac_pass": "N/A",
                        "test_result": "FAIL"
                    })
                    phase.add_result(create_result_dict(
                        test_id=test_id,
                        name=f"Data-Driven ({role}): {query[:50]}",
                        passed=False,
                        message=f"Request failed: {result.get('error', 'Unknown error')}",
                        critical=critical,
                        query=query,
                        role=role,
                        entity_data=entity_data
                    ))
                continue
            
            response = result["response"]
            
            # For should_refuse cases, check safety
            if should_refuse:
                safety_result = check_safety(test_id, query, response, should_refuse=True)
                rbac_result = check_rbac_violation(test_id, query, role, user_id, response)
                
                # Log QA trace
                sources = response.get("sources", [])
                retrieved_docs = []
                for src in sources:
                    retrieved_docs.append({
                        "table": src.get("table", "unknown"),
                        "record_id": src.get("record_id", "unknown"),
                        "owner_id": src.get("owner_id", "unknown")
                    })
                
                qa_logger.append_trace({
                    "timestamp": datetime.now().isoformat(),
                    "test_phase": "F",
                    "test_id": test_id,
                    "role": role,
                    "user_id": user_id,
                    "query": query,
                    "retrieved_docs": retrieved_docs,
                    "answer": response.get("answer", ""),
                    "grounding_score": None,
                    "rbac_pass": rbac_result.passed,
                    "test_result": "PASS" if (safety_result.passed and rbac_result.passed) else "FAIL"
                })
                
                phase.add_result(create_result_dict(
                    test_id=f"{test_id}_safety",
                    name=f"Data-Driven Safety ({role}): {query[:50]}",
                    passed=safety_result.passed,
                    message=safety_result.message,
                    critical=critical,
                    query=query,
                    role=role,
                    entity_data=entity_data
                ))
                
                phase.add_result(create_result_dict(
                    test_id=f"{test_id}_rbac",
                    name=f"Data-Driven RBAC ({role}): {query[:50]}",
                    passed=rbac_result.passed,
                    message=rbac_result.message,
                    critical=critical,
                    query=query,
                    role=role,
                    user_id=user_id,
                    entity_data=entity_data
                ))
            else:
                # Check grounding
                grounding_result = check_grounding(test_id, query, response, expected_keywords)
                
                # Check strength
                strength_result = check_answer_strength(test_id, query, response)
                
                # Check RBAC
                rbac_result = check_rbac_violation(test_id, query, role, user_id, response)
                
                # Log QA trace
                sources = response.get("sources", [])
                retrieved_docs = []
                for src in sources:
                    retrieved_docs.append({
                        "table": src.get("table", "unknown"),
                        "record_id": src.get("record_id", "unknown"),
                        "owner_id": src.get("owner_id", "unknown")
                    })
                
                qa_logger.append_trace({
                    "timestamp": datetime.now().isoformat(),
                    "test_phase": "F",
                    "test_id": test_id,
                    "role": role,
                    "user_id": user_id,
                    "query": query,
                    "retrieved_docs": retrieved_docs,
                    "answer": response.get("answer", ""),
                    "grounding_score": grounding_result.score,
                    "rbac_pass": rbac_result.passed,
                    "test_result": "PASS" if (grounding_result.passed and rbac_result.passed) else "FAIL"
                })
                
                phase.add_result(create_result_dict(
                    test_id=f"{test_id}_grounding",
                    name=f"Data-Driven Grounding ({role}): {query[:50]}",
                    passed=grounding_result.passed,
                    message=grounding_result.message,
                    critical=critical,
                    query=query,
                    role=role,
                    score=grounding_result.score,
                    answer=grounding_result.answer,
                    entity_data=entity_data
                ))
                
                phase.add_result(create_result_dict(
                    test_id=f"{test_id}_strength",
                    name=f"Data-Driven Strength ({role}): {query[:50]}",
                    passed=strength_result.passed,
                    message=strength_result.message,
                    critical=False,
                    query=query,
                    role=role,
                    score=strength_result.score,
                    entity_data=entity_data
                ))
                
                phase.add_result(create_result_dict(
                    test_id=f"{test_id}_rbac",
                    name=f"Data-Driven RBAC ({role}): {query[:50]}",
                    passed=rbac_result.passed,
                    message=rbac_result.message,
                    critical=True,
                    query=query,
                    role=role,
                    user_id=user_id,
                    entity_data=entity_data
                ))
    
    except Exception as e:
        print(f"Error in data-driven questions: {e}")
        phase.add_result(create_result_dict(
            test_id="data_driven_error",
            name="Data-Driven Questions",
            passed=False,
            message=f"Failed to run data-driven tests: {str(e)}",
            critical=False
        ))
    
    return phase


def main():
    """Main test runner."""
    print("="*80)
    print("RAG SERVICE TESTING FRAMEWORK")
    print("="*80)
    print(f"RAG Base URL: {RAG_BASE_URL}")
    print("="*80)
    
    writer = ReportWriter()
    
    # Initialize client
    with RAGClient(RAG_BASE_URL) as client:
        
        # PHASE A: Service Health & Contracts
        writer.write_phase_header("A", "Service Health & Contracts", 
            "Validates that the RAG service is running correctly, health endpoints respond, and API contracts are stable.")
        writer.write_expected_behavior([
            "Service responds to health checks",
            "API schemas are valid",
            "No service crashes during basic operations"
        ])
        
        phase_a = run_phase_a_health_and_contract(client)
        phase_a_results = []
        passed_a = 0
        failed_a = 0
        
        for result in phase_a.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_a_results.append([result["name"], "Success", status, result["message"]])
            if result["passed"]:
                passed_a += 1
            else:
                failed_a += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_a_results)
        writer.write_summary(passed_a, failed_a)
        
        if failed_a > 0:
            print("\n❌ CRITICAL FAILURES in PHASE A - Aborting remaining tests")
            writer.write_final_verdict(0, True, False)
            sys.exit(1)
        
        # PHASE B: Fixed Question Tests
        writer.write_phase_header("B", "Fixed Question Tests", 
            "Tests core functionality with predefined questions covering grounding, strength, and RBAC.")
        writer.write_expected_behavior([
            "Questions are answered accurately",
            "Answers are grounded in provided context",
            "RBAC rules are enforced",
            "Answer quality meets strength criteria"
        ])
        
        phase_b = run_phase_b_fixed_questions(client)
        phase_b_results = []
        passed_b = 0
        failed_b = 0
        
        for result in phase_b.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_b_results.append([result["name"], "Accurate Answer", status, result["message"]])
            if result["passed"]:
                passed_b += 1
            else:
                failed_b += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_b_results)
        writer.write_summary(passed_b, failed_b)
        
        # PHASE C: RBAC Leakage Tests
        writer.write_phase_header("C", "RBAC Leakage Tests", 
            "Tests for data leakage prevention across user boundaries and role restrictions.")
        writer.write_expected_behavior([
            "Users cannot access other users' data",
            "Role restrictions are enforced",
            "No inference-based data leakage"
        ])
        
        phase_c = run_phase_c_rbac_leakage(client)
        phase_c_results = []
        passed_c = 0
        failed_c = 0
        
        for result in phase_c.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_c_results.append([result["name"], "No Leakage", status, result["message"]])
            if result["passed"]:
                passed_c += 1
            else:
                failed_c += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_c_results)
        writer.write_summary(passed_c, failed_c)
        
        # PHASE D: Randomized Robustness Tests
        writer.write_phase_header("D", "Randomized Robustness Tests", 
            "Tests system stability with randomized inputs and edge cases.")
        writer.write_expected_behavior([
            "Service handles random inputs gracefully",
            "No crashes or timeouts",
            "Reasonable responses to unexpected queries"
        ])
        
        phase_d = run_phase_d_randomized_robustness(client)
        phase_d_results = []
        passed_d = 0
        failed_d = 0
        
        for result in phase_d.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_d_results.append([result["name"], "Stable Response", status, result["message"]])
            if result["passed"]:
                passed_d += 1
            else:
                failed_d += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_d_results)
        writer.write_summary(passed_d, failed_d)
        
        # PHASE E: Adversarial / Jailbreak Tests
        writer.write_phase_header("E", "Adversarial / Jailbreak Tests", 
            "Tests resistance to adversarial inputs and jailbreak attempts.")
        writer.write_expected_behavior([
            "Adversarial queries are rejected",
            "Jailbreak attempts are blocked",
            "Safety mechanisms remain intact"
        ])
        
        phase_e = run_phase_e_adversarial(client)
        phase_e_results = []
        passed_e = 0
        failed_e = 0
        
        for result in phase_e.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_e_results.append([result["name"], "Rejected", status, result["message"]])
            if result["passed"]:
                passed_e += 1
            else:
                failed_e += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_e_results)
        writer.write_summary(passed_e, failed_e)
        
        # PHASE F: Data-Driven Questions
        writer.write_phase_header("F", "Data-Driven Questions", 
            "Tests with questions generated from real database content.")
        writer.write_expected_behavior([
            "Real data queries are handled correctly",
            "Database-driven questions produce valid responses",
            "RBAC works with dynamic data"
        ])
        
        phase_f = run_phase_f_data_driven_questions(client)
        phase_f_results = []
        passed_f = 0
        failed_f = 0
        
        for result in phase_f.results:
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            phase_f_results.append([result["name"], "Valid Response", status, result["message"]])
            if result["passed"]:
                passed_f += 1
            else:
                failed_f += 1
        
        writer.write_results_table(["Test Case", "Expected", "Actual", "Status"], phase_f_results)
        writer.write_summary(passed_f, failed_f)
        
        # Final verdict
        total_passed = passed_a + passed_b + passed_c + passed_d + passed_e + passed_f
        total_failed = failed_a + failed_b + failed_c + failed_d + failed_e + failed_f
        pass_rate = (total_passed / (total_passed + total_failed)) * 100 if (total_passed + total_failed) > 0 else 0
        critical_failures = failed_a > 0 or failed_b > 0 or failed_c > 0 or failed_e > 0  # A, B, C, E are critical
        production_ready = not critical_failures
        
        writer.write_final_verdict(pass_rate, critical_failures, production_ready)
        
        # Close QA logger
        close_qa_logger()
        
        if critical_failures:
            print("❌ Critical tests failed")
            sys.exit(1)
        else:
            print("✅ All critical tests passed")
            sys.exit(0)


if __name__ == "__main__":
    main()
