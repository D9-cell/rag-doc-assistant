from typing import Dict, Any

def serialize_borrow_transaction(record: Dict[str, Any]) -> str:
    # RBAC-safe: Do NOT include user_id or user_name in serialized output
    # Only include book information and dates
    book = record.get("book_title") or "Unknown Book"
    borrow_date = record.get("borrow_date", "Unknown Date")
    due_date = record.get("due_date", "Unknown Date")
    return_date = record.get("return_date", "Not returned yet")
    status = record.get("status", "Active")
    
    return (
        f"Borrow Transaction:\n"
        f"Book: {book}\n"
        f"Borrowed: {borrow_date}\n"
        f"Due: {due_date}\n"
        f"Returned: {return_date}\n"
        f"Status: {status}"
    )
