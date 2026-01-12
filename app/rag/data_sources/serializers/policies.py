from typing import Dict, Any

def serialize_system_config(record: Dict[str, Any]) -> str:
    key = record.get("config_key") or record.get("key", "Unknown Key")
    value = record.get("config_value") or record.get("value", "Unknown Value")
    desc = record.get("description", "")
    
    return (
        f"System Configuration:\n"
        f"Setting: {key}\n"
        f"Value: {value}\n"
        f"Description: {desc}"
    )
