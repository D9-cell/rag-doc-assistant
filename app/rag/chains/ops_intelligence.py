from typing import Dict, Any
from langchain_mistralai import ChatMistralAI
from langchain_core.output_parsers import StrOutputParser

from app.rag.config import settings
from app.rag.retrieval.retriever import retrieve_documents
from app.rag.prompts.ops_intelligence_prompt import OPS_INTELLIGENCE_PROMPT
from app.rag.chains.utils import format_docs

llm = ChatMistralAI(
    model="mistral-tiny",
    api_key=settings.MISTRAL_API_KEY,
    temperature=0.2
)

def analyze_fine_hotspots(role: str = "library_head", user_id: int = None) -> Dict[str, Any]:
    """
    Analyzes patterns in fines to identify hotspots and root causes.
    """
    query = "fines amount reason status"
    docs = retrieve_documents(query, role, user_id, k=20)
    
    if not docs:
        return {
            "answer": "Insufficient data to analyze fine patterns.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = OPS_INTELLIGENCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze fine patterns:
1. What are the most common reasons for fines?
2. Are there any users with multiple fines?
3. What trends or hotspots do you observe?
4. What operational actions should be taken?"""
    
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


def explain_renewal_blockers(role: str = "library_head", user_id: int = None) -> Dict[str, Any]:
    """
    Identifies and explains why renewals are being blocked.
    """
    query = "borrow transaction renewal status"
    docs = retrieve_documents(query, role, user_id, k=15)
    
    if not docs:
        return {
            "answer": "No renewal data available for analysis.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = OPS_INTELLIGENCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze renewal patterns:
1. What patterns exist in renewal requests?
2. What are the common blockers preventing renewals?
3. Are there policy or system issues causing problems?
4. What should be addressed?"""
    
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


def summarize_overdue_trends(role: str = "library_head", user_id: int = None) -> Dict[str, Any]:
    """
    Summarizes overdue book trends and patterns.
    """
    query = "borrow transaction overdue due date returned"
    docs = retrieve_documents(query, role, user_id, k=20)
    
    if not docs:
        return {
            "answer": "No overdue transaction data available.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = OPS_INTELLIGENCE_PROMPT | llm | StrOutputParser()
    
    question = """Analyze overdue trends:
1. How many transactions are overdue?
2. What is the typical overdue duration?
3. Are there patterns by user or book type?
4. What interventions are recommended?"""
    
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


def assess_user_risk(target_user_id: int, role: str = "library_head", analyst_user_id: int = None) -> Dict[str, Any]:
    """
    Assesses risk profile of a specific user based on their history.
    """
    query = f"user {target_user_id} borrow fine transaction"
    docs = retrieve_documents(query, role, analyst_user_id, k=15)
    
    if not docs:
        return {
            "answer": f"No data available for user {target_user_id}.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = OPS_INTELLIGENCE_PROMPT | llm | StrOutputParser()
    
    question = f"""Assess risk profile for user {target_user_id}:
1. What is their borrowing history?
2. Do they have any fines or overdue items?
3. What is their compliance pattern?
4. What risk level would you assign (low/medium/high)?
5. What actions should be taken?"""
    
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
