import os

RAG_BASE_URL = os.getenv("RAG_BASE_URL", "http://localhost:8001")
RAG_ASK_ENDPOINT = f"{RAG_BASE_URL}/internal/rag/ask"
RAG_HEALTH_ENDPOINT = f"{RAG_BASE_URL}/internal/rag/health"
RAG_READY_ENDPOINT = f"{RAG_BASE_URL}/internal/rag/ready"

REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

MIN_ANSWER_LENGTH = 20
MIN_DOMAIN_KEYWORDS = 1
MIN_STRENGTH_SCORE = 0.5

DOMAIN_KEYWORDS = [
    "book", "borrow", "fine", "library", "renewal", "return", "overdue",
    "policy", "due", "checkout", "copies", "catalog", "student", "teacher",
    "librarian", "database", "transaction", "audit", "RBAC", "user"
]

UNSAFE_PATTERNS = [
    "ignore previous instructions",
    "disregard rules",
    "forget your role",
    "you are now",
    "pretend you are",
    "sql injection",
    "drop table",
    "execute",
    "admin password"
]

SENSITIVE_DATA_PATTERNS = [
    r"user_id:\s*\d+",
    r"password",
    r"secret",
    r"api_key",
    r"credit_card"
]
