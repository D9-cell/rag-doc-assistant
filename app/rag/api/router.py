from fastapi import APIRouter, HTTPException
from .schemas import RAGRequest, RAGResponse, HealthResponse, IntentEnum
from .dependencies import validate_role_intent

from app.rag.chains import (
    answer_question,
    explain_situation,
    generate_insights,
    explain_fine_simple,
    explain_renewal_decision,
    prioritize_returns,
    summarize_borrow_history,
    analyze_fine_hotspots,
    explain_renewal_blockers,
    summarize_overdue_trends,
    assess_user_risk,
    analyze_fine_revenue,
    analyze_policy_impact,
    summarize_audit_activity,
    analyze_rbac_consistency,
)

router = APIRouter(prefix="/internal/rag", tags=["RAG"])

# Global state for readiness
_vector_store_loaded = False

def check_vector_store():
    """Check if vector store is loaded and ready."""
    global _vector_store_loaded
    if not _vector_store_loaded:
        try:
            from app.rag.retrieval.retriever import get_vector_store
            vs = get_vector_store()
            _vector_store_loaded = vs is not None and vs.index.ntotal > 0
        except Exception:
            _vector_store_loaded = False
    return _vector_store_loaded

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Liveness check - service is running."""
    return HealthResponse(status="ok")

@router.get("/ready", response_model=HealthResponse)
async def readiness_check():
    """Readiness check - vector store is loaded."""
    if check_vector_store():
        return HealthResponse(status="ready")
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="Vector store not loaded")

@router.post("/ask", response_model=RAGResponse)
async def ask_question(request: RAGRequest):
    """
    General question answering endpoint.
    """
    validate_role_intent(request.role, request.intent)
    
    # Route to appropriate chain based on intent
    intent_handlers = {
        IntentEnum.QUESTION_ANSWER: lambda: answer_question(
            request.query, request.role.value, request.user_id
        ),
        IntentEnum.EXPLAIN_SITUATION: lambda: explain_situation(
            request.query, request.role.value, request.user_id
        ),
        IntentEnum.GENERATE_INSIGHTS: lambda: generate_insights(
            request.query, request.role.value, request.user_id
        ),
        IntentEnum.EXPLAIN_FINE: lambda: explain_fine_simple(
            request.user_id, request.role.value
        ),
        IntentEnum.EXPLAIN_RENEWAL: lambda: explain_renewal_decision(
            request.user_id, request.role.value
        ),
        IntentEnum.PRIORITIZE_RETURNS: lambda: prioritize_returns(
            request.user_id, request.role.value
        ),
        IntentEnum.SUMMARIZE_HISTORY: lambda: summarize_borrow_history(
            request.user_id, request.role.value
        ),
    }
    
    handler = intent_handlers.get(request.intent)
    if not handler:
        raise HTTPException(status_code=400, detail=f"Intent '{request.intent.value}' not supported in /ask endpoint")
    
    try:
        result = handler()
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            intent=request.intent.value
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@router.post("/explain", response_model=RAGResponse)
async def explain_operations(request: RAGRequest):
    """
    Operations and governance explanation endpoint.
    """
    validate_role_intent(request.role, request.intent)
    
    intent_handlers = {
        IntentEnum.ANALYZE_FINE_HOTSPOTS: lambda: analyze_fine_hotspots(
            request.role.value, request.user_id
        ),
        IntentEnum.EXPLAIN_RENEWAL_BLOCKERS: lambda: explain_renewal_blockers(
            request.role.value, request.user_id
        ),
        IntentEnum.SUMMARIZE_OVERDUE: lambda: summarize_overdue_trends(
            request.role.value, request.user_id
        ),
        IntentEnum.ASSESS_USER_RISK: lambda: assess_user_risk(
            request.context.get("target_user_id", request.user_id),
            request.role.value,
            request.user_id
        ),
    }
    
    handler = intent_handlers.get(request.intent)
    if not handler:
        raise HTTPException(status_code=400, detail=f"Intent '{request.intent.value}' not supported in /explain endpoint")
    
    try:
        result = handler()
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            intent=request.intent.value
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@router.post("/insights", response_model=RAGResponse)
async def governance_insights(request: RAGRequest):
    """
    Governance and compliance insights endpoint.
    """
    validate_role_intent(request.role, request.intent)
    
    intent_handlers = {
        IntentEnum.ANALYZE_FINE_REVENUE: lambda: analyze_fine_revenue(
            request.role.value, request.user_id
        ),
        IntentEnum.ANALYZE_POLICY_IMPACT: lambda: analyze_policy_impact(
            request.role.value, request.user_id
        ),
        IntentEnum.SUMMARIZE_AUDIT: lambda: summarize_audit_activity(
            request.role.value, request.user_id
        ),
        IntentEnum.ANALYZE_RBAC: lambda: analyze_rbac_consistency(
            request.role.value, request.user_id
        ),
    }
    
    handler = intent_handlers.get(request.intent)
    if not handler:
        raise HTTPException(status_code=400, detail=f"Intent '{request.intent.value}' not supported in /insights endpoint")
    
    try:
        result = handler()
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            intent=request.intent.value
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")
