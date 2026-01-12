"""
QA Trace Logger - Persistent logging of RAG questions and answers.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from decimal import Decimal
from typing import Any, Dict, Optional


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that handles Decimal types."""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


class QATraceLogger:
    """Centralized logger for RAG test questions and answers."""
    
    def __init__(self, output_format: str = "md"):
        """
        Initialize the QA trace logger.
        
        Args:
            output_format: "md" for Markdown or "jsonl" for JSON Lines
        """
        self.output_format = output_format
        self.log_dir = Path(__file__).parent.parent.parent / "logs"
        self.log_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = "md" if output_format == "md" else "jsonl"
        self.log_file = self.log_dir / f"rag_qa_trace_{timestamp}.{ext}"
        
        self.file_handle = None
        self._initialize_log_file()
    
    def _initialize_log_file(self):
        """Initialize log file and write header if Markdown."""
        self.file_handle = open(self.log_file, "a", encoding="utf-8")
        
        if self.output_format == "md":
            self.file_handle.write("# RAG QA Trace Log\n\n")
            self.file_handle.write(f"**Generated:** {datetime.now().isoformat()}\n\n")
            self.file_handle.write("---\n\n")
            self.file_handle.flush()
    
    def append_trace(self, entry: Dict[str, Any]):
        """
        Append a trace entry to the log file.
        
        Args:
            entry: Dictionary containing trace information with required fields:
                - timestamp (ISO-8601)
                - test_phase (A-F)
                - role
                - user_id
                - query
                - retrieved_docs (list of dicts with table, record_id, owner_id)
                - answer
                - grounding_score (optional)
                - rbac_pass (bool)
                - test_result (PASS/FAIL)
        """
        if not self.file_handle:
            return
        
        try:
            if self.output_format == "jsonl":
                self._write_jsonl_entry(entry)
            else:
                self._write_markdown_entry(entry)
            
            self.file_handle.flush()
        except Exception as e:
            print(f"Warning: Failed to write trace entry: {e}")
    
    def _write_jsonl_entry(self, entry: Dict[str, Any]):
        """Write entry as JSON line."""
        json_line = json.dumps(entry, cls=DecimalEncoder, ensure_ascii=False)
        self.file_handle.write(json_line + "\n")
    
    def _write_markdown_entry(self, entry: Dict[str, Any]):
        """Write entry as Markdown section."""
        self.file_handle.write(f"## Test Phase {entry.get('test_phase', 'UNKNOWN')}\n\n")
        self.file_handle.write(f"**Timestamp:** {entry.get('timestamp', 'N/A')}\n\n")
        self.file_handle.write(f"**Role:** {entry.get('role', 'N/A')}\n\n")
        self.file_handle.write(f"**User ID:** {entry.get('user_id', 'N/A')}\n\n")
        self.file_handle.write(f"**Test ID:** {entry.get('test_id', 'N/A')}\n\n")
        
        query = entry.get("query", "N/A")
        self.file_handle.write(f"**Query:**\n```\n{query}\n```\n\n")
        
        retrieved_docs = entry.get("retrieved_docs", [])
        if retrieved_docs:
            self.file_handle.write(f"**Retrieved Documents:** ({len(retrieved_docs)} docs)\n\n")
            for idx, doc in enumerate(retrieved_docs, 1):
                self.file_handle.write(f"{idx}. Table: `{doc.get('table', 'N/A')}`, ")
                self.file_handle.write(f"Record ID: `{doc.get('record_id', 'N/A')}`, ")
                self.file_handle.write(f"Owner ID: `{doc.get('owner_id', 'N/A')}`\n")
            self.file_handle.write("\n")
        else:
            self.file_handle.write("**Retrieved Documents:** None\n\n")
        
        answer = entry.get("answer", "N/A")
        self.file_handle.write(f"**Answer:**\n```\n{answer}\n```\n\n")
        
        grounding_score = entry.get("grounding_score")
        if grounding_score is not None:
            if isinstance(grounding_score, Decimal):
                grounding_score = float(grounding_score)
            self.file_handle.write(f"**Grounding Score:** {grounding_score:.2f}\n\n")
        else:
            self.file_handle.write("**Grounding Score:** N/A\n\n")
        
        rbac_pass = entry.get("rbac_pass", "N/A")
        self.file_handle.write(f"**RBAC Pass:** {rbac_pass}\n\n")
        
        test_result = entry.get("test_result", "N/A")
        result_emoji = "✅" if test_result == "PASS" else "❌" if test_result == "FAIL" else "⚠️"
        self.file_handle.write(f"**Test Result:** {result_emoji} {test_result}\n\n")
        
        self.file_handle.write("---\n\n")
    
    def close(self):
        """Close the log file."""
        if self.file_handle:
            if self.output_format == "md":
                self.file_handle.write(f"\n\n**Log completed:** {datetime.now().isoformat()}\n")
            self.file_handle.close()
            self.file_handle = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Global logger instance (singleton pattern)
_global_logger: Optional[QATraceLogger] = None


def get_qa_logger(output_format: str = "md") -> QATraceLogger:
    """Get or create the global QA trace logger."""
    global _global_logger
    if _global_logger is None:
        _global_logger = QATraceLogger(output_format=output_format)
    return _global_logger


def close_qa_logger():
    """Close the global QA trace logger."""
    global _global_logger
    if _global_logger:
        _global_logger.close()
        _global_logger = None
