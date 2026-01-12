from typing import Dict, Any, Optional
from langchain_mistralai import ChatMistralAI
from langchain_core.output_parsers import StrOutputParser

from app.rag.config import settings
from app.rag.retrieval.retriever import retrieve_documents, is_authorized_for_query
from app.rag.prompts.qa_prompt import QA_PROMPT
from app.rag.chains.utils import format_docs

llm = ChatMistralAI(
    model="mistral-tiny", # or mistral-small, mistral-medium, mistral-large
    api_key=settings.MISTRAL_API_KEY,
    temperature=0
)

def answer_question(query: str, role: str, user_id: Optional[int] = None) -> Dict[str, Any]:
    # 1. Secure Retrieval
    docs = retrieve_documents(query, role, user_id)
    
    # 2. MANDATORY AUTHORIZATION GATE - NO LLM if unauthorized
    intent = "question_answer"  # Default intent for this chain
    if not is_authorized_for_query(role, user_id, intent, docs, query):
        return {
            "answer": "I don't have access to that information.",
            "sources": [],
            "confidence": 0.0
        }

    # 3. Format Context
    context_str = format_docs(docs)
    
    # 4. LLM Chain (only called if authorized)
    chain = QA_PROMPT | llm | StrOutputParser()
    
    try:
        response = chain.invoke({"context": context_str, "question": query})
        
        # Simple confidence set to 1.0 if successful (could be more sophisticated)
        return {
            "answer": response,
            "sources": [d.metadata for d in docs],
            "confidence": 1.0
        }
    except Exception as e:
        return {
            "answer": f"Error generating answer: {e}",
            "sources": [],
            "confidence": 0.0
        }
