from typing import Dict, Any

def serialize_book(record: Dict[str, Any]) -> str:
    """
    Serializes a book record into a natural language string.
    """
    title = record.get("title", "Unknown Title")
    isbn = record.get("isbn", "N/A")
    category = record.get("category", "Uncategorized")
    pub = record.get("publisher", "Unknown Publisher")
    year = record.get("published_year", "")
    
    # If author is joined
    author = record.get("author_name") or record.get("author", "Unknown Author")
    
    return (
        f"Book Information:\n"
        f"Title: {title}\n"
        f"Author: {author}\n"
        f"ISBN: {isbn}\n"
        f"Category: {category}\n"
        f"Publisher: {pub} {year}".strip()
    )

def serialize_book_copy(record: Dict[str, Any]) -> str:
    """
    Serializes a specific book copy.
    """
    copy_id = record.get("id")
    book_title = record.get("book_title", "Unknown Book")
    status = record.get("status", "Unknown Status")
    # Assuming 'location' or similar exists
    return (
        f"Book Copy:\n"
        f"Copy ID: {copy_id}\n"
        f"Book: {book_title}\n"
        f"Status: {status}"
    )

def serialize_author(record: Dict[str, Any]) -> str:
    name = record.get("name", "Unknown")
    bio = record.get("bio", "No biography available.")
    return f"Author: {name}\nBio: {bio}"
