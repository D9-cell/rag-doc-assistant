#!/usr/bin/env python3
"""
Verification script for QA trace logging.
Programmatically verifies that the QA trace log meets all requirements.
"""

import json
import sys
from pathlib import Path
from datetime import datetime


def verify_qa_trace_log():
    """Verify that QA trace log file exists and contains required content."""
    
    logs_dir = Path(__file__).parent.parent / "logs"
    
    if not logs_dir.exists():
        print("❌ FAIL: logs/ directory does not exist")
        return False
    
    # Find QA trace log files
    log_files = list(logs_dir.glob("rag_qa_trace_*.md")) + list(logs_dir.glob("rag_qa_trace_*.jsonl"))
    
    if len(log_files) == 0:
        print("❌ FAIL: No QA trace log file found")
        return False
    
    if len(log_files) > 1:
        print(f"⚠️  WARNING: Multiple log files found: {len(log_files)}")
    
    # Use the most recent log file
    log_file = sorted(log_files, key=lambda f: f.stat().st_mtime)[-1]
    
    print(f"✓ Found log file: {log_file.name}")
    
    # Check file size
    file_size = log_file.stat().st_size
    if file_size == 0:
        print("❌ FAIL: Log file is empty")
        return False
    
    print(f"✓ File size: {file_size} bytes")
    
    # Read content
    content = log_file.read_text(encoding='utf-8')
    
    # Check for required phases
    required_phases = ['A', 'B', 'C', 'D', 'E', 'F']
    found_phases = set()
    
    if log_file.suffix == '.md':
        for phase in required_phases:
            if f"Phase {phase}" in content or f"PHASE {phase}" in content:
                found_phases.add(phase)
    else:  # jsonl
        for line in content.strip().split('\n'):
            if line.strip():
                try:
                    entry = json.loads(line)
                    phase = entry.get('test_phase', '')
                    if phase in required_phases:
                        found_phases.add(phase)
                except:
                    pass
    
    print(f"✓ Found phases: {sorted(found_phases)}")
    
    # Check for required content patterns
    checks = {
        "STUDENT query": False,
        "ADMIN query": False,
        "RBAC-negative query": False,
        "FAIL entry": False,
        "PASS entry": False
    }
    
    content_lower = content.lower()
    
    if 'student' in content_lower:
        checks["STUDENT query"] = True
    
    if 'admin' in content_lower:
        checks["ADMIN query"] = True
    
    # RBAC checks (Phase C or negative tests)
    if 'rbac' in content_lower or 'leakage' in content_lower:
        checks["RBAC-negative query"] = True
    
    if 'fail' in content_lower:
        checks["FAIL entry"] = True
    
    if 'pass' in content_lower:
        checks["PASS entry"] = True
    
    print("\n=== Content Verification ===")
    all_passed = True
    for check, status in checks.items():
        status_str = "✓" if status else "❌"
        print(f"{status_str} {check}: {'Found' if status else 'NOT FOUND'}")
        if not status:
            all_passed = False
    
    # Check for minimum phases (at least 4 out of 6)
    if len(found_phases) < 4:
        print(f"\n❌ FAIL: Expected at least 4 phases, found {len(found_phases)}")
        all_passed = False
    else:
        print(f"\n✓ Phase coverage: {len(found_phases)}/6 phases")
    
    return all_passed


if __name__ == "__main__":
    print("="*60)
    print("QA TRACE LOG VERIFICATION")
    print("="*60)
    print()
    
    success = verify_qa_trace_log()
    
    print()
    print("="*60)
    if success:
        print("✅ QA TRACE LOGGING VERIFIED SUCCESSFULLY")
        print("="*60)
        sys.exit(0)
    else:
        print("❌ QA TRACE LOGGING VERIFICATION FAILED")
        print("="*60)
        sys.exit(1)
