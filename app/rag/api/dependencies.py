from fastapi import HTTPException
from .schemas import RoleEnum, IntentEnum

# Define which intents are allowed for each role
ROLE_INTENT_MATRIX = {
    RoleEnum.STUDENT: {
        IntentEnum.EXPLAIN_FINE,
        IntentEnum.EXPLAIN_RENEWAL,
        IntentEnum.PRIORITIZE_RETURNS,
        IntentEnum.SUMMARIZE_HISTORY,
        IntentEnum.QUESTION_ANSWER,
        IntentEnum.EXPLAIN_SITUATION,
    },
    RoleEnum.TEACHER: {
        IntentEnum.EXPLAIN_FINE,
        IntentEnum.EXPLAIN_RENEWAL,
        IntentEnum.PRIORITIZE_RETURNS,
        IntentEnum.SUMMARIZE_HISTORY,
        IntentEnum.QUESTION_ANSWER,
        IntentEnum.EXPLAIN_SITUATION,
    },
    RoleEnum.LIBRARY_WORKER: {
        IntentEnum.ANALYZE_FINE_HOTSPOTS,
        IntentEnum.EXPLAIN_RENEWAL_BLOCKERS,
        IntentEnum.SUMMARIZE_OVERDUE,
        IntentEnum.ASSESS_USER_RISK,
        IntentEnum.QUESTION_ANSWER,
        IntentEnum.EXPLAIN_SITUATION,
        IntentEnum.GENERATE_INSIGHTS,
    },
    RoleEnum.LIBRARY_HEAD: {
        IntentEnum.ANALYZE_FINE_HOTSPOTS,
        IntentEnum.EXPLAIN_RENEWAL_BLOCKERS,
        IntentEnum.SUMMARIZE_OVERDUE,
        IntentEnum.ASSESS_USER_RISK,
        IntentEnum.ANALYZE_FINE_REVENUE,
        IntentEnum.ANALYZE_POLICY_IMPACT,
        IntentEnum.SUMMARIZE_AUDIT,
        IntentEnum.ANALYZE_RBAC,
        IntentEnum.QUESTION_ANSWER,
        IntentEnum.EXPLAIN_SITUATION,
        IntentEnum.GENERATE_INSIGHTS,
    },
    RoleEnum.ADMIN: {
        # Admin has access to all intents
        intent for intent in IntentEnum
    }
}

def validate_role_intent(role: RoleEnum, intent: IntentEnum):
    """
    Validates that the given role is allowed to use the given intent.
    """
    allowed_intents = ROLE_INTENT_MATRIX.get(role, set())
    
    if intent not in allowed_intents:
        raise HTTPException(
            status_code=403,
            detail=f"Role '{role.value}' is not authorized to use intent '{intent.value}'"
        )
