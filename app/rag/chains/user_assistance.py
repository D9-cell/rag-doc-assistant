from typing import Dict, Any, Optional
from langchain_mistralai import ChatMistralAI
from langchain_core.output_parsers import StrOutputParser

from app.rag.config import settings
from app.rag.retrieval.retriever import retrieve_documents
from app.rag.prompts.user_assistance_prompt import USER_ASSISTANCE_PROMPT
from app.rag.chains.utils import format_docs

llm = ChatMistralAI(
    model="mistral-tiny",
    api_key=settings.MISTRAL_API_KEY,
    temperature=0.3
)

def explain_renewal_decision(user_id: int, role: str = "student") -> Dict[str, Any]:
    """
    Explains why a book renewal was approved or denied.
    """
    query = f"renewal decision book borrow user {user_id}"
    docs = retrieve_documents(query, role, user_id, k=5)
    
    if not docs:
        return {
            "answer": "I don't have enough information about your renewal requests.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = USER_ASSISTANCE_PROMPT | llm | StrOutputParser()
    
    question = "Why was my book renewal approved or denied? Explain in simple terms."
    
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


def explain_fine_simple(user_id: int, role: str = "student") -> Dict[str, Any]:
    """
    Explains fines in simple, user-friendly language.
    """
    query = f"fine user {user_id}"
    docs = retrieve_documents(query, role, user_id, k=5)
    
    if not docs:
        return {
            "answer": "I don't have any information about fines on your account.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = USER_ASSISTANCE_PROMPT | llm | StrOutputParser()
    
    question = "Why do I have this fine? Explain what happened in simple terms."
    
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


def prioritize_returns(user_id: int, role: str = "student") -> Dict[str, Any]:
    """
    Helps user prioritize which books to return first.
    """
    query = f"borrow transaction user {user_id} due date"
    docs = retrieve_documents(query, role, user_id, k=10)
    
    if not docs:
        return {
            "answer": "I don't have information about your borrowed books.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = USER_ASSISTANCE_PROMPT | llm | StrOutputParser()
    
    question = "Which books should I return first to avoid fines? List them in priority order."
    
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


def summarize_borrow_history(user_id: int, role: str = "student") -> Dict[str, Any]:
    """
    Provides a friendly summary of borrowing history.
    """
    query = f"borrow transaction user {user_id} history"
    docs = retrieve_documents(query, role, user_id, k=10)
    
    if not docs:
        return {
            "answer": "I don't have information about your borrowing history.",
            "sources": [],
            "confidence": 0.0
        }
    
    context_str = format_docs(docs)
    chain = USER_ASSISTANCE_PROMPT | llm | StrOutputParser()
    
    question = "Summarize my borrowing history. How many books have I borrowed? Any patterns?"
    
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
