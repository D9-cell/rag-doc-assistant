#!/usr/bin/env python3
"""
Database schema inspection script
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rag_tests.db.db_client import DBClient

def inspect_database():
    client = DBClient()

    print("🔍 Inspecting database schema...")
    print("=" * 80)

    # Get all tables
    try:
        tables_query = "SHOW TABLES"
        tables = client.execute_query(tables_query)
        print(f"📋 Found {len(tables)} tables:")
        for table in tables:
            table_name = list(table.values())[0]
            print(f"  - {table_name}")

        print("\n" + "=" * 80)

        # Inspect key tables
        key_tables = ['students', 'teachers', 'library_workers', 'users', 'fines', 'borrows', 'books']

        for table_name in key_tables:
            if any(table_name in str(t) for t in tables):
                print(f"\n🔍 Table: {table_name}")
                try:
                    desc_query = f"DESCRIBE {table_name}"
                    columns = client.execute_query(desc_query)
                    print("  Columns:")
                    for col in columns:
                        print(f"    - {col['Field']} ({col['Type']})")

                    # Sample data
                    sample_query = f"SELECT * FROM {table_name} LIMIT 3"
                    sample_data = client.execute_query(sample_query)
                    print(f"  Sample data ({len(sample_data)} rows):")
                    if sample_data:
                        for row in sample_data:
                            print(f"    {row}")
                    else:
                        print("    (no data)")

                except Exception as e:
                    print(f"  ❌ Error inspecting {table_name}: {e}")
            else:
                print(f"\n❌ Table {table_name} not found")

    except Exception as e:
        print(f"❌ Database connection error: {e}")

if __name__ == "__main__":
    inspect_database()
