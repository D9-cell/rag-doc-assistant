from typing import Dict, Any, Optional
from langchain_mistralai import ChatMistralAI
from langchain_core.output_parsers import StrOutputParser

from app.rag.config import settings
from app.rag.retrieval.retriever import retrieve_documents, is_authorized_for_query
from app.rag.prompts.insight_prompt import INSIGHT_PROMPT
from app.rag.chains.utils import format_docs

llm = ChatMistralAI(
    model="mistral-tiny",
    api_key=settings.MISTRAL_API_KEY,
    temperature=0.2
)

def generate_insights(query: str, role: str, user_id: Optional[int] = None) -> Dict[str, Any]:
    # RBAC: Insights are for ADMIN and LIBRARY_HEAD only
    if role not in ["admin", "library_head"]:
        return {
            "answer": "I don't have access to that information.",
            "sources": [],
            "confidence": 0.0
        }
    
    # Likely need more docs for insights
    docs = retrieve_documents(query, role, user_id, k=10)
    
    # MANDATORY AUTHORIZATION GATE - NO LLM if unauthorized
    intent = "insight"
    if not is_authorized_for_query(role, user_id, intent, docs, query):
        return {
            "answer": "I don't have access to that information.",
            "sources": [],
            "confidence": 0.0
        }

    context_str = format_docs(docs)
    chain = INSIGHT_PROMPT | llm | StrOutputParser()
    
    try:
        response = chain.invoke({"context": context_str, "question": query})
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
