from typing import Dict, Any

def serialize_audit_log_summary(record: Dict[str, Any]) -> str:
    action = record.get("action", "Unknown Action")
    user = record.get("user_id", "System")
    timestamp = record.get("created_at", "Unknown Time")
    details = record.get("details", "")[:100] # Truncate for summary
    
    return (
        f"Audit Log Summary:\n"
        f"Time: {timestamp}\n"
        f"User: {user}\n"
        f"Action: {action}\n"
        f"Preview: {details}..."
    )
