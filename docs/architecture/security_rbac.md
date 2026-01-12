# Security & RBAC

## RBAC Enforcement Model

Access control enforced at **retrieval time** using metadata filters:

| Role             | Access Rules                                                              |
|------------------|---------------------------------------------------------------------------|
| `student`        | Own borrow records, own fines, public policies, public books              |
| `teacher`        | Own borrow records, own fines, public policies, public books              |
| `library_worker` | All borrow records, all fines (masked user data), all policies, all books |
| `library_head`   | All operational data, policy management, audit summaries                  |
| `admin`          | Full access including sensitive audit logs, RBAC changes                  |

## Implementation Details

**Core Security Principle**: Filters applied before LLM sees any context - no post-processing trust required.

- `app/rag/retrieval/rbac.py` → `get_rbac_filter(role, user_id)`
- Metadata tags on vector store chunks determine visibility
- Role-based filtering happens at similarity search time
- Unauthorized documents are never retrieved or sent to LLM

## Security Features

### 1. Retrieval-Time Filtering

- Documents tagged with role visibility metadata
- Vector search results filtered by user permissions
- No data leakage through inference attacks

### 2. Authorization Gates

- Pre-LLM authorization checks
- Query intent validation
- User ownership verification

### 3. Data Masking

- Sensitive user data masked for library workers
- Audit logs restricted to admin roles
- No cross-user data access

## Threat Model

### Prevented Attacks

- **Inference Leaks**: LLM cannot explain absence of unauthorized data
- **Cross-User Access**: Strict user ID filtering
- **Role Escalation**: Role validation at API level
- **Data Exfiltration**: Retrieval filtering prevents unauthorized access

### Security Assumptions

- Backend API handles user authentication
- RAG service trusts role/user_id from backend
- Database connections are secure
- Vector store is not directly accessible

## Request Validation

### Endpoint: `POST /internal/rag/ask`

```json
{
  "query": "Why do I have a fine?",
  "role": "student",
  "user_id": 49,
  "intent": "explain_fine",
  "context": {}
}
```

**Security Validations**:

- `role`: Must be one of allowed roles
- `user_id`: Must be valid integer for non-admin queries
- `intent`: Must match allowed intents for role
- Query content scanned for unauthorized patterns

## Error Handling

- **401 Unauthorized**: Invalid role or missing permissions
- **403 Forbidden**: Attempted access to restricted data
- **422 Unprocessable**: Invalid request format or parameters
- **500 Internal Error**: System failures (no data leakage)
