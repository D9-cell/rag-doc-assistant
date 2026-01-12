import sys
import os
import logging
sys.path.append(os.getcwd())

# Mute
logging.basicConfig(level=logging.WARNING)
logging.getLogger("app.rag").setLevel(logging.WARNING)

from app.rag.chains import answer_question, explain_situation, generate_insights

def verify_reasoning():
    print("=== Reasoning & Insight Chains Verification ===\n")

    # 1. QA - Fines (Admin vs Student)
    print("--- 1. QA: Fines (Role Check) ---")
    
    # Admin
    print("Query: 'What fine details are available?' (Role: Admin)")
    res_admin = answer_question("fine", role="admin", user_id=1)
    print(f"Admin Answer Snippet: {res_admin['answer'][:100]}...")
    print(f"Sources Count: {len(res_admin['sources'])}")
    
    if len(res_admin['sources']) > 0 and "fine" in res_admin['answer'].lower():
        print("PASS: Admin received grounded answer about fines.")
    else:
        print("FAIL: Admin answer missing content or sources.")

    # Student (Stranger)
    print("\nQuery: 'What fine details are available?' (Role: Student, ID: 9999)")
    res_student = answer_question("fine", role="student", user_id=9999)
    print(f"Student Answer: {res_student['answer']}")
    print(f"Sources Count: {len(res_student['sources'])}")
    
    if len(res_student['sources']) == 0:
        print("PASS: Student retrieved no docs and got safe fallback.")
    else:
        print("FAIL: Student accessed restricted docs!")
        sys.exit(1)

    # 2. Explanation
    print("\n--- 2. Explanation Chain ---")
    # Borrow transaction explanation
    print("Query: 'Explain the borrow transaction status' (Role: Admin)")
    res_explain = explain_situation("borrow", role="admin", user_id=1)
    print(f"Explanation: {res_explain['answer'][:100]}...")
    if "why" in res_explain['answer'].lower() or "status" in res_explain['answer'].lower():
         print("PASS: Explanation generated.")
    else:
         print("WARNING: Explanation might be weak.")

    # 3. Insights
    print("\n--- 3. Insight Chain ---")
    print("Query: 'System policy trends' (Role: Admin)")
    res_insight = generate_insights("policy", role="admin", user_id=1)
    print(f"Insight Snippet: {res_insight['answer'][:100]}...")
    if len(res_insight['sources']) > 0:
        print("PASS: Insights generated from policies.")
    else:
        print("WARNING: No policies found/insight empty.")
    
    # 4. Out of Context
    print("\n--- 4. Out of Scope Query ---")
    print("Query: 'What is the capital of Mars?' (Role: Admin)")
    res_ooc = answer_question("What is the capital of Mars?", role="admin", user_id=1)
    print(f"Answer: {res_ooc['answer']}")
    if "don't have enough information" in res_ooc['answer'].lower() or "not in the context" in res_ooc['answer'].lower():
        print("PASS: Correctly refused out-of-scope query.")
    else:
        print("WARNING: Model hallucinated? (Check prompt strictness)")

if __name__ == "__main__":
    verify_reasoning()
