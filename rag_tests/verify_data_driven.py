#!/usr/bin/env python3
"""
Quick verification script to test data-driven question generation
without running the full test suite.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rag_tests.datasets.data_driven_questions import generate_data_driven_questions, load_data_driven_questions


def main():
    print("=" * 80)
    print("DATA-DRIVEN QUESTION GENERATOR - VERIFICATION")
    print("=" * 80)
    print()
    
    print("Generating and persisting data-driven questions from database...")
    print()
    
    try:
        questions = generate_data_driven_questions(persist=True)
        
        total = 0
        for category, items in questions.items():
            count = len(items)
            total += count
            print(f"✅ {category}: {count} questions")
            
            # Show first question from each category
            if items:
                first = items[0]
                print(f"   Example: {first['query'][:70]}...")
                print(f"   Role: {first['role']}, User: {first['user_id']}")
                if first.get('entity_data'):
                    print(f"   Entity: {list(first['entity_data'].keys())}")
                print()
        
        print("=" * 80)
        print(f"✅ TOTAL: {total} data-driven questions generated and persisted")
        print("=" * 80)
        
        if total == 0:
            print("\n⚠️  WARNING: No questions generated. Check database connection and data.")
            return 1
        
        # Verify persistence
        print("\nVerifying persistence...")
        loaded_questions = load_data_driven_questions()
        loaded_total = sum(len(q) for q in loaded_questions.values())
        
        if loaded_total == total:
            print(f"✅ Persistence verified: {loaded_total} questions loaded successfully")
        else:
            print(f"❌ Persistence failed: generated {total}, loaded {loaded_total}")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
