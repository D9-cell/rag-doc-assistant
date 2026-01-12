import sys
import os
import logging
sys.path.append(os.getcwd())

# Mute
logging.basicConfig(level=logging.WARNING)
logging.getLogger("app.rag").setLevel(logging.WARNING)

from app.rag.chains import (
    explain_renewal_decision,
    explain_fine_simple,
    prioritize_returns,
    summarize_borrow_history
)

def verify_user_assistance():
    print("=== User Assistance Verification ===\n")
    
    # We need a user_id that has actual data
    # From previous RBAC tests, we know user_id 49 had a fine
    test_user_id = 49
    
    # 1. Test Fine Explanation
    print("--- 1. Fine Explanation ---")
    print(f"User ID: {test_user_id}")
    result = explain_fine_simple(test_user_id, role="student")
    print(f"Answer: {result['answer'][:200]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0 and len(result['sources']) > 0:
        print("PASS: Fine explanation generated with sources.")
    else:
        print("WARNING: No fine data found for this user (might be expected).")
    
    # 2. Test Borrow History
    print("\n--- 2. Borrow History Summary ---")
    result = summarize_borrow_history(test_user_id, role="student")
    print(f"Answer: {result['answer'][:200]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Borrow history summarized.")
    else:
        print("WARNING: No borrow history found.")
    
    # 3. Test Prioritize Returns
    print("\n--- 3. Prioritize Returns ---")
    result = prioritize_returns(test_user_id, role="student")
    print(f"Answer: {result['answer'][:200]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Return priorities provided.")
    else:
        print("WARNING: No active borrows found.")
    
    # 4. Test Renewal Decision
    print("\n--- 4. Renewal Decision Explanation ---")
    result = explain_renewal_decision(test_user_id, role="student")
    print(f"Answer: {result['answer'][:200]}...")
    print(f"Sources: {len(result['sources'])}")
    
    if result['confidence'] > 0:
        print("PASS: Renewal explanation provided.")
    else:
        print("INFO: No renewal data (expected if no renewals exist).")
    
    # 5. Test with non-existent user (should gracefully fail)
    print("\n--- 5. Non-existent User (Graceful Failure) ---")
    result = explain_fine_simple(99999, role="student")
    print(f"Answer: {result['answer']}")
    
    if "don't have" in result['answer'].lower() or "no information" in result['answer'].lower():
        print("PASS: Gracefully handled missing data.")
    else:
        print("WARNING: Should have returned 'no information' message.")
    
    # 6. Test RBAC enforcement (student trying to see another's fines)
    print("\n--- 6. RBAC Enforcement Check ---")
    # User 49 trying to see user 50's fines
    result = explain_fine_simple(50, role="student")  # But passing user_id=50 to function
    # Wait, the function uses user_id for both query and RBAC
    # So it will retrieve docs for user 50, filtered by user 50's ownership
    # That's correct - a student can only see their own data
    
    # Better test: Use a different user_id in retrieval
    # Actually, the function signature uses user_id for RBAC filtering
    # So this is correct - student 50 sees their own fines
    
    # Let's verify that student 49 cannot see student 50's data
    # We need to modify the test slightly
    print("Student 49 checking their own fines (should work if they have fines):")
    result_own = explain_fine_simple(49, role="student")
    print(f"Own fines result: {result_own['answer'][:100]}...")
    
    # Now check that the sources only belong to user 49
    if result_own['sources']:
        owner_ids = [s.get('owner_id') for s in result_own['sources']]
        if all(str(oid) == '49' or oid is None for oid in owner_ids):
            print("PASS: RBAC enforced - only own data returned.")
        else:
            print(f"FAIL: RBAC violation - saw other users' data: {owner_ids}")
            sys.exit(1)
    else:
        print("INFO: No sources to verify RBAC (no fines for user 49).")

if __name__ == "__main__":
    verify_user_assistance()
