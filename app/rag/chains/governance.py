from typing import Dict, Any
from langchain_mistralai import ChatMistralAI
from langchain_core.output_parsers import StrOutputParser

from app.rag.config import settings
from app.rag.retrieval.retriever import retrieve_documents
from app.rag.prompts.governance_prompt import GOVERNANCE_PROMPT
from app.rag.chains.utils import format_docs

llm = ChatMistralAI(
    model="mistral-tiny",
    api_key=settings.MISTRAL_API_KEY,
    temperature=0.0  # Maximum determinism for governance
)

def analyze_fine_revenue(role: str = "admin", user_id: int = None) -> Dict[str, Any]:
    """
    Analyzes fine revenue patterns and policy compliance.
    """
    query = "fines amount status waived"
    docs = retrieve_documents(query, role, user_id, k=20)
    
    if not docs:
        return {
            "answer": "Insufficient data to analyze fine revenue patterns.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = GOVERNANCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze fine revenue patterns:
1. What is the total fine amount recorded in the data?
2. How many fines are paid vs unpaid vs waived?
3. What patterns exist in fine amounts and reasons?
4. Are there any compliance concerns regarding fine administration?
Provide specific evidence from the records."""
    
    try:
        response = chain.invoke({"context": context_str, "question": question})
        return {
            "answer": response,
            "sources": [d.metadata for d in docs],
            "confidence": 1.0
        }
    except Exception as e:
        return {
            "answer": f"Error: {e}",
            "sources": [],
            "confidence": 0.0
        }


def analyze_policy_impact(role: str = "admin", user_id: int = None) -> Dict[str, Any]:
    """
    Analyzes the impact of library policies on operations.
    """
    query = "system_configs policy configuration"
    docs = retrieve_documents(query, role, user_id, k=15)
    
    if not docs:
        return {
            "answer": "No policy configuration data available for analysis.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = GOVERNANCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze policy configurations:
1. What policies are currently configured in the system?
2. What are the key parameters and their values?
3. How might these policies impact library operations?
4. Are there any policy inconsistencies or gaps?
Cite specific configuration keys and values."""
    
    try:
        response = chain.invoke({"context": context_str, "question": question})
        return {
            "answer": response,
            "sources": [d.metadata for d in docs],
            "confidence": 1.0
        }
    except Exception as e:
        return {
            "answer": f"Error: {e}",
            "sources": [],
            "confidence": 0.0
        }


def summarize_audit_activity(role: str = "admin", user_id: int = None) -> Dict[str, Any]:
    """
    Summarizes audit log activity for compliance review.
    """
    query = "audit_logs action entity actor"
    docs = retrieve_documents(query, role, user_id, k=25)
    
    if not docs:
        return {
            "answer": "No audit log data available for review.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = GOVERNANCE_PROMPT | llm | StrOutputParser()
    
    question = """Summarize audit activity:
1. What types of actions are recorded in the audit logs?
2. Who are the primary actors performing these actions?
3. What entities are being modified most frequently?
4. Are there any unusual patterns or compliance concerns?
Cite specific audit log IDs and actors."""
    
    try:
        response = chain.invoke({"context": context_str, "question": question})
        return {
            "answer": response,
            "sources": [d.metadata for d in docs],
            "confidence": 1.0
        }
    except Exception as e:
        return {
            "answer": f"Error: {e}",
            "sources": [],
            "confidence": 0.0
        }


def analyze_rbac_consistency(role: str = "admin", user_id: int = None) -> Dict[str, Any]:
    """
    Analyzes RBAC implementation consistency across the system.
    """
    # This will look at user roles, permissions, and access patterns
    query = "user role permission access"
    docs = retrieve_documents(query, role, user_id, k=20)
    
    if not docs:
        return {
            "answer": "Insufficient data to analyze RBAC consistency.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = GOVERNANCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze RBAC implementation:
1. What user roles are present in the system?
2. What access patterns are evident from the data?
3. Are there any inconsistencies in role assignments or permissions?
4. What governance improvements are recommended?
Cite specific user IDs, roles, and access records."""
    
    try:
        response = chain.invoke({"context": context_str, "question": question})
        return {
            "answer": response,
            "sources": [d.metadata for d in docs],
            "confidence": 1.0
        }
    except Exception as e:
        return {
            "answer": f"Error: {e}",
            "sources": [],
            "confidence": 0.0
        }
