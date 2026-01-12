from typing import List
from langchain_core.documents import Document

def format_docs(docs: List[Document]) -> str:
    """
    Formats documents into a string for LLM context, including metadata for citation.
    RBAC-safe: Strips owner_id and sensitive IDs from formatted output.
    """
    formatted = []
    for doc in docs:
        # Create safe metadata without exposing owner_id or row_id in context
        table_name = doc.metadata.get('table', 'unknown')
        source_info = f"[Table: {table_name}]"
        formatted.append(f"Source {source_info}:\n{doc.page_content}")
    return "\n\n".join(formatted)
