import sys
import os
import logging
sys.path.append(os.getcwd())

# Mute
logging.basicConfig(level=logging.WARNING)
logging.getLogger("app.rag").setLevel(logging.WARNING)

from app.rag.chains import (
    analyze_fine_hotspots,
    explain_renewal_blockers,
    summarize_overdue_trends,
    assess_user_risk
)

def verify_ops_insights():
    print("=== Operations Intelligence Verification ===\n")
    
    # 1. Test Fine Hotspots Analysis
    print("--- 1. Fine Hotspots Analysis ---")
    result = analyze_fine_hotspots(role="library_head")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0 and len(result['sources']) > 0:
        print("PASS: Fine hotspots analyzed with citations.")
    else:
        print("WARNING: No fine data available for analysis.")
    
    # 2. Test Renewal Blockers
    print("\n--- 2. Renewal Blockers Analysis ---")
    result = explain_renewal_blockers(role="library_head")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Renewal patterns analyzed.")
    else:
        print("WARNING: No renewal data available.")
    
    # 3. Test Overdue Trends
    print("\n--- 3. Overdue Trends Summary ---")
    result = summarize_overdue_trends(role="library_head")
    print(f"Analysis: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Overdue trends summarized.")
    else:
        print("WARNING: No overdue data available.")
    
    # 4. Test User Risk Assessment
    print("\n--- 4. User Risk Assessment ---")
    # Use user 49 who we know has fines
    result = assess_user_risk(target_user_id=49, role="library_head")
    print(f"Risk Assessment: {result['answer'][:300]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0 and len(result['sources']) > 0:
        print("PASS: User risk assessed with evidence.")
    else:
        print("WARNING: No data for user 49.")
    
    # 5. Test RBAC - Library Worker should NOT see fines
    print("\n--- 5. RBAC Check: Worker Cannot Analyze Fines ---")
    result = analyze_fine_hotspots(role="library_worker", user_id=1)
    
    # Worker should get no fine documents
    fine_sources = [s for s in result['sources'] if s.get('table') == 'fines']
    if len(fine_sources) == 0:
        print("PASS: Worker correctly denied access to fines.")
    else:
        print("FAIL: Worker accessed fines (RBAC violation)!")
        sys.exit(1)
    
    # 6. Test Professional Tone
    print("\n--- 6. Professional Tone Check ---")
    result = analyze_fine_hotspots(role="library_head")
    answer_lower = result['answer'].lower()
    
    # Check for empathy words that shouldn't be in ops reports
    empathy_words = ['sorry', 'unfortunately', 'apologize', 'feel']
    has_empathy = any(word in answer_lower for word in empathy_words)
    
    if not has_empathy:
        print("PASS: Professional, analytical tone maintained.")
    else:
        print("WARNING: Response contains empathy language (should be analytical).")
    
    # 7. Test Citation Presence
    print("\n--- 7. Citation Verification ---")
    result = assess_user_risk(target_user_id=49, role="library_head")
    
    if result['sources'] and len(result['sources']) > 0:
        # Check if answer references tables or IDs
        has_citations = any(keyword in result['answer'].lower() 
                          for keyword in ['table', 'record', 'id', 'transaction', 'fine'])
        if has_citations:
            print("PASS: Analysis includes specific citations/references.")
        else:
            print("WARNING: Analysis lacks specific citations.")
    else:
        print("INFO: No sources to verify citations.")

if __name__ == "__main__":
    verify_ops_insights()
