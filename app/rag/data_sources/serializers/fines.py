from typing import Dict, Any

def serialize_fine(record: Dict[str, Any]) -> str:
    # RBAC-safe: Do NOT include user_id or user_name in serialized output
    # Only include fine details
    amount = record.get("amount", "0.00")
    reason = record.get("reason", "Unknown")
    status = record.get("status", "Unpaid")
    date = record.get("fine_date") or record.get("created_at", "Unknown Date")
    
    return (
        f"Fine Record:\n"
        f"Amount: ${amount}\n"
        f"Reason: {reason}\n"
        f"Status: {status}\n"
        f"Date: {date}"
    )
