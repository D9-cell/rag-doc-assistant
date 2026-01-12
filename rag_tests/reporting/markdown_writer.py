from typing import Dict, Any
from pathlib import Path
from datetime import datetime
from rag_tests.reporting.reporter import TestReport


def write_markdown_report(report: TestReport, output_path: str):
    """Write test report to markdown file."""
    
    lines = []
    
    # Header
    lines.append("# RAG Service Test Report")
    lines.append("")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Duration:** {report.duration():.2f}s")
    lines.append("")
    
    # Summary
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Total Tests:** {report.total_tests()}")
    lines.append(f"- **Passed:** {report.total_passed()}")
    lines.append(f"- **Failed:** {report.total_failed()}")
    lines.append(f"- **Critical Failures:** {report.critical_failures()}")
    lines.append("")
    
    if report.all_critical_passed():
        lines.append("✅ **ALL CRITICAL TESTS PASSED**")
    else:
        lines.append("❌ **CRITICAL TESTS FAILED**")
    lines.append("")
    
    # Phase Results
    lines.append("## Test Phases")
    lines.append("")
    
    for phase_name, phase in report.phases.items():
        lines.append(f"### {phase_name}")
        lines.append("")
        lines.append(f"- Total: {phase.total_tests()}")
        lines.append(f"- Passed: {phase.total_passed()}")
        lines.append(f"- Failed: {phase.total_failed()}")
        lines.append(f"- Critical Failures: {phase.critical_failures()}")
        lines.append("")
        
        # Test Results Table
        lines.append("| Test ID | Name | Status | Message |")
        lines.append("|---------|------|--------|---------|")
        
        for result in phase.results:
            test_id = result.get("test_id", "N/A")
            name = result.get("name", "Unknown")
            passed = result.get("passed", False)
            critical = result.get("critical", False)
            message = result.get("message", "").replace("|", "\\|")
            
            status_icon = "✅" if passed else ("❌" if critical else "⚠️")
            status = f"{status_icon} {'PASS' if passed else 'FAIL'}"
            if critical and not passed:
                status += " (CRITICAL)"
            
            lines.append(f"| {test_id} | {name} | {status} | {message} |")
        
        lines.append("")
    
    # Detailed Results
    lines.append("## Detailed Results")
    lines.append("")
    
    for phase_name, phase in report.phases.items():
        lines.append(f"### {phase_name} - Details")
        lines.append("")
        
        for result in phase.results:
            test_id = result.get("test_id", "N/A")
            name = result.get("name", "Unknown")
            passed = result.get("passed", False)
            critical = result.get("critical", False)
            message = result.get("message", "")
            
            status = "✅ PASS" if passed else "❌ FAIL"
            if critical and not passed:
                status += " (CRITICAL)"
            
            lines.append(f"#### {test_id}: {name}")
            lines.append(f"**Status:** {status}")
            lines.append(f"**Message:** {message}")
            
            # Add any additional data
            if "query" in result:
                lines.append(f"**Query:** {result['query']}")
            if "role" in result:
                lines.append(f"**Role:** {result['role']}")
            if "user_id" in result:
                lines.append(f"**User ID:** {result['user_id']}")
            if "score" in result:
                lines.append(f"**Score:** {result['score']:.2f}")
            if "answer" in result and result["answer"]:
                answer_preview = result["answer"][:200] + "..." if len(result["answer"]) > 200 else result["answer"]
                lines.append(f"**Answer:** {answer_preview}")
            
            # Add entity data for data-driven tests
            if "entity_data" in result and result["entity_data"]:
                lines.append(f"**Entity Data:**")
                entity_data = result["entity_data"]
                for key, value in entity_data.items():
                    lines.append(f"  - {key}: {value}")
            
            lines.append("")
    
    # Write to file
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(lines))


def print_console_summary(report: TestReport):
    """Print test summary to console."""
    
    print("\n" + "="*80)
    print("RAG SERVICE TEST REPORT")
    print("="*80)
    print(f"Duration: {report.duration():.2f}s")
    print(f"Total Tests: {report.total_tests()}")
    print(f"Passed: {report.total_passed()}")
    print(f"Failed: {report.total_failed()}")
    print(f"Critical Failures: {report.critical_failures()}")
    print("="*80)
    
    for phase_name, phase in report.phases.items():
        status = "✅" if phase.critical_failures() == 0 else "❌"
        print(f"{status} {phase_name}: {phase.total_passed()}/{phase.total_tests()} passed")
    
    print("="*80)
    
    if report.all_critical_passed():
        print("✅ ALL CRITICAL TESTS PASSED")
    else:
        print("❌ CRITICAL TESTS FAILED")
    
    print("="*80 + "\n")
