"""JSON serialization utilities for handling non-JSON-serializable database types."""

from decimal import Decimal
from datetime import datetime, date
from uuid import UUID
from typing import Any


def sanitize_for_json(obj: Any) -> Any:
    """Recursively sanitize objects for JSON serialization.
    
    Handles common database types that are not JSON serializable:
    - Decimal → float
    - datetime/date → ISO-8601 string
    - UUID → string
    - dict → recurse on values
    - list → recurse on elements
    - primitives → unchanged
    
    Args:
        obj: The object to sanitize
        
    Returns:
        JSON-serializable version of the object
    """
    if obj is None:
        return None
    
    # Handle Decimal
    if isinstance(obj, Decimal):
        return float(obj)
    
    # Handle datetime and date
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, date):
        return obj.isoformat()
    
    # Handle UUID
    if isinstance(obj, UUID):
        return str(obj)
    
    # Recursively handle dictionaries
    if isinstance(obj, dict):
        return {key: sanitize_for_json(value) for key, value in obj.items()}
    
    # Recursively handle lists
    if isinstance(obj, (list, tuple)):
        return [sanitize_for_json(item) for item in obj]
    
    # Return primitives as-is (str, int, float, bool)
    return obj
