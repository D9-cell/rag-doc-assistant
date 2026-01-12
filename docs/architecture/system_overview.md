# System Overview

The Library RAG Service is a **standalone HTTP microservice** that provides intelligent query answering, fine explanation, renewal decision logic, operational insights, and governance analytics for the library management system. It operates independently from the main backend API and enforces role-based access control at the retrieval level.

## Why Separate from Backend?

- **Isolation**: RAG service has distinct dependencies (vector stores, LLM APIs, embeddings) that would bloat the main backend
- **Scalability**: Can be scaled independently based on query load
- **Security**: RBAC enforcement happens at retrieval time, preventing data leakage
- **Maintainability**: Clear separation of concerns - backend handles CRUD, RAG handles intelligence
- **Performance**: Async LLM calls don't block backend transactions

## Key Capabilities

- **RBAC-Aware Retrieval**: Filters documents based on user role and ownership at query time
- **Multi-Chain Reasoning**: Specialized chains for Q&A, explanations, insights, governance, operations
- **Grounded Generation**: All answers backed by retrieved context from vector store
- **MySQL Integration**: Real-time data fetching for user-specific reasoning
- **Production Hardening**: Health checks, timeouts, request limits, thread-safe operations

## Data Sources

### 1. MySQL Database (Primary)

Real-time operational data fetched during ingestion and query time:

- **Books & Copies**: Catalog, availability, metadata
- **Borrow Transactions**: Issue/return records, user history
- **Fines**: Active fines, payment history, calculations
- **Policies**: Renewal rules, borrowing limits, fine structures
- **Audit Logs**: Role changes, security events, compliance records

### 2. Vector Store (FAISS)

Embedded document chunks stored in `app/rag/vector_store/chroma_db/`:

- **Source**: MySQL serialized data chunks
- **Embeddings**: Mistral AI `mistral-embed` model
- **Metadata**: Role visibility tags, user ownership, entity types
- **Updates**: Incremental sync via `sync_manager` tracking cursors

## RBAC Enforcement Model

Access control enforced at **retrieval time** using metadata filters:

| Role             | Access Rules                                                              |
|------------------|---------------------------------------------------------------------------|
| `student`        | Own borrow records, own fines, public policies, public books              |
| `teacher`        | Own borrow records, own fines, public policies, public books              |
| `library_worker` | All borrow records, all fines (masked user data), all policies, all books |
| `library_head`   | All operational data, policy management, audit summaries                  |
| `admin`          | Full access including sensitive audit logs, RBAC changes                  |

**Implementation**:

- `app/rag/retrieval/rbac.py` → `get_rbac_filter(role, user_id)`
- Filters applied before LLM sees any context
- No post-processing trust required

## Request Contract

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

**Fields**:

- `query`: Natural language question or request
- `role`: One of `student`, `teacher`, `library_worker`, `library_head`, `admin`
- `user_id`: Database user ID for RBAC filtering (optional for admin queries)
- `intent`: Chain selector - `question_answer`, `explain_fine`, `explain_renewal`, `prioritize_returns`, etc.
- `context`: Optional additional metadata (reserved for future use)

**Response**:

```json
{
  "answer": "You have a fine of $5 because...",
  "sources": ["borrow_49_2024", "fine_123"],
  "confidence": 0.85,
  "intent": "explain_fine"
}
```
