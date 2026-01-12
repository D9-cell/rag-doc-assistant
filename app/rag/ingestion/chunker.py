try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter # type: ignore
except ImportError:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
try:
    from langchain.schema import Document # type: ignore
except ImportError:
    from langchain_core.documents import Document
from typing import List, Dict, Any

class Chunker:
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    def chunk(self, text: str, metadata: Dict[str, Any]) -> List[Document]:
        """
        Splits text into semantic chunks and attaches metadata.
        """
        if not text:
            return []
        
        # If the text is small enough, return as one document
        if len(text) < self.splitter._chunk_size:
            return [Document(page_content=text, metadata=metadata)]
            
        return self.splitter.create_documents([text], metadatas=[metadata])
