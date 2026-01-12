import sys
import os
import logging
sys.path.append(os.getcwd())

# Mute
logging.basicConfig(level=logging.WARNING)
logging.getLogger("app.rag").setLevel(logging.WARNING)

from app.rag.chains import (
    analyze_fine_revenue,
    analyze_policy_impact,
    summarize_audit_activity,
    analyze_rbac_consistency
)

def verify_governance():
    print("=== Governance AI Verification ===\n")
    
    # 1. Test Fine Revenue Analysis
    print("--- 1. Fine Revenue Analysis ---")
    result = analyze_fine_revenue(role="admin")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0 and len(result['sources']) > 0:
        print("PASS: Fine revenue analyzed with citations.")
        
        # Check for formal language
        if any(word in result['answer'].lower() for word in ['recorded', 'data', 'evidence', 'source']):
            print("PASS: Formal, evidence-based language used.")
        else:
            print("WARNING: Language may not be sufficiently formal.")
    else:
        print("WARNING: No fine data available.")
    
    # 2. Test Policy Impact Analysis
    print("\n--- 2. Policy Impact Analysis ---")
    result = analyze_policy_impact(role="admin")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Policy impact analyzed.")
    else:
        print("WARNING: No policy configuration data available.")
    
    # 3. Test Audit Activity Summary
    print("\n--- 3. Audit Activity Summary ---")
    result = summarize_audit_activity(role="admin")
    print(f"Summary: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0 and len(result['sources']) > 0:
        print("PASS: Audit activity summarized with citations.")
    else:
        print("WARNING: No audit log data available.")
    
    # 4. Test RBAC Consistency Analysis
    print("\n--- 4. RBAC Consistency Analysis ---")
    result = analyze_rbac_consistency(role="admin")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: RBAC consistency analyzed.")
    else:
        print("WARNING: Insufficient RBAC data.")
    
    # 5. Test Conservative Language (No Speculation)
    print("\n--- 5. Conservative Language Check ---")
    result = analyze_fine_revenue(role="admin")
    answer_lower = result['answer'].lower()
    
    # Check for speculative words that shouldn't be in governance reports
    speculative_words = ['might', 'could', 'possibly', 'perhaps', 'maybe', 'probably']
    has_speculation = any(word in answer_lower for word in speculative_words)
    
    if not has_speculation:
        print("PASS: Conservative, non-speculative language maintained.")
    else:
        print("WARNING: Response contains speculative language (should be fact-based).")
    
    # 6. Test Citation Specificity
    print("\n--- 6. Citation Specificity Check ---")
    result = analyze_fine_revenue(role="admin")
    
    if result['sources']:
        # Check if answer references specific IDs or tables
        has_specific_refs = any(keyword in result['answer'].lower() 
                               for keyword in ['id:', 'table:', 'record', 'source ['])
        if has_specific_refs:
            print("PASS: Analysis includes specific citations.")
        else:
            print("WARNING: Analysis lacks specific record references.")
    else:
        print("INFO: No sources to verify citations.")
    
    # 7. Test RBAC Enforcement (Non-admin should have limited access)
    print("\n--- 7. RBAC Enforcement Check ---")
    result = analyze_fine_revenue(role="library_worker", user_id=1)
    
    # Worker should not see fine data
    if len(result['sources']) == 0:
        print("PASS: Non-admin correctly restricted from governance data.")
    else:
        fine_sources = [s for s in result['sources'] if s.get('table') == 'fines']
        if len(fine_sources) == 0:
            print("PASS: RBAC enforced (no fine access for worker).")
        else:
            print("FAIL: RBAC violation - worker accessed fines!")
            sys.exit(1)
    
    # 8. Test Insufficient Data Handling
    print("\n--- 8. Insufficient Data Handling ---")
    # Query for something unlikely to exist
    result = analyze_rbac_consistency(role="student", user_id=99999)
    
    if "insufficient" in result['answer'].lower() or "no data" in result['answer'].lower():
        print("PASS: Correctly handles insufficient data.")
    else:
        print("WARNING: Should explicitly state when data is insufficient.")

if __name__ == "__main__":
    verify_governance()
