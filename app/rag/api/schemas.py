from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any
from enum import Enum

class RoleEnum(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    LIBRARY_WORKER = "library_worker"
    LIBRARY_HEAD = "library_head"
    ADMIN = "admin"

class IntentEnum(str, Enum):
    # User assistance
    EXPLAIN_FINE = "explain_fine"
    EXPLAIN_RENEWAL = "explain_renewal"
    PRIORITIZE_RETURNS = "prioritize_returns"
    SUMMARIZE_HISTORY = "summarize_history"
    
    # Operations
    ANALYZE_FINE_HOTSPOTS = "analyze_fine_hotspots"
    EXPLAIN_RENEWAL_BLOCKERS = "explain_renewal_blockers"
    SUMMARIZE_OVERDUE = "summarize_overdue"
    ASSESS_USER_RISK = "assess_user_risk"
    
    # Governance
    ANALYZE_FINE_REVENUE = "analyze_fine_revenue"
    ANALYZE_POLICY_IMPACT = "analyze_policy_impact"
    SUMMARIZE_AUDIT = "summarize_audit"
    ANALYZE_RBAC = "analyze_rbac"
    
    # General
    QUESTION_ANSWER = "question_answer"
    EXPLAIN_SITUATION = "explain_situation"
    GENERATE_INSIGHTS = "generate_insights"

class RAGRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    role: RoleEnum
    user_id: int = Field(..., ge=1)
    intent: IntentEnum
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    @field_validator('query')
    @classmethod
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be empty")
        return v.strip()

class RAGResponse(BaseModel):
    answer: str
    sources: list
    confidence: float
    intent: str
    
class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
