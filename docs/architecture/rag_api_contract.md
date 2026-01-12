# RAG API Contract

**Version:** 1.0.0  
**Last Updated:** December 30, 2025  
**Service:** Library RAG Service  
**Base URL:** `http://localhost:8001` (configurable via `RAG_PORT`)

---

## Table of Contents

1. [Service Overview](#service-overview)
2. [Why RAG is a Separate Service](#why-rag-is-a-separate-service)
3. [Exposed Endpoints](#exposed-endpoints)
4. [Request Schema](#request-schema)
5. [Validation Rules](#validation-rules)
6. [RBAC Assumptions](#rbac-assumptions)
7. [Error Responses](#error-responses)
8. [Timeout & Failure Behavior](#timeout--failure-behavior)
9. [Non-Goals](#non-goals)

---

## Service Overview

The **RAG Service** is an internal HTTP microservice that provides intelligent, RBAC-aware document retrieval and contextual reasoning for the library management system. It operates as a **stateless**, **internal-only** service that processes natural language queries and returns grounded, source-attributed answers.

**Core Capabilities:**

- **RBAC-Aware Retrieval**: Documents filtered by role and user ownership at query time
- **Multi-Chain Reasoning**: Specialized chains for Q&A, explanations, insights, governance, and operations
- **Grounded Generation**: All answers backed by retrieved context from vector store
- **MySQL Integration**: Real-time data fetching for user-specific reasoning
- **Production Hardening**: Health checks, timeouts, request limits, thread-safe operations

**Technology Stack:**

- FastAPI (async HTTP server)
- LangChain (chain orchestration)
- FAISS (vector similarity search)
- Mistral AI (embeddings + LLM generation)
- MySQL (operational data source)

---

## Why RAG is a Separate Service

### Architectural Rationale

| Concern | Justification |
|---------|--------------|
| **Isolation** | RAG has distinct dependencies (vector stores, LLM APIs, embeddings) that would bloat the main backend |
| **Scalability** | Can be scaled independently based on query load (e.g., during peak hours) |
| **Security** | RBAC enforcement happens at retrieval time, preventing data leakage even if backend is compromised |
| **Maintainability** | Clear separation of concerns - backend handles CRUD, RAG handles intelligence |
| **Performance** | Async LLM calls don't block backend transactions or user-facing operations |
| **Failure Isolation** | RAG downtime doesn't crash the backend; backend can degrade gracefully |

### Communication Pattern

```
User → Backend API (port 8000) → RAG Service (port 8001) → Backend
         ↓                              ↓
    Auth & Session                 Intelligence
```

- **Backend**: Handles authentication, session management, CRUD operations
- **RAG**: Handles document retrieval, reasoning, and LLM generation
- **Contract**: HTTP POST with JSON payload, no shared state

---

## Exposed Endpoints

### 1. Query Endpoint

**`POST /internal/rag/ask`**

Primary endpoint for all RAG queries. Intent-based routing to specialized chains.

**Purpose**: Process natural language queries with RBAC-aware context retrieval and chain-based reasoning.

---

### 2. Health Check (Liveness)

**`GET /internal/rag/health`**

**Purpose**: Liveness probe for container orchestration (Kubernetes, Docker Compose).

**Response** (200 OK):

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

**Use Case**: Kubernetes liveness probe to restart unhealthy pods.

---

### 3. Readiness Check

**`GET /internal/rag/ready`**

**Purpose**: Readiness probe to determine if service can handle traffic (vector store loaded).

**Response** (200 OK):

```json
{
  "status": "ready",
  "version": "1.0.0"
}
```

**Response** (503 Service Unavailable):

```json
{
  "detail": "Vector store not loaded"
}
```

**Use Case**: Kubernetes readiness probe to delay traffic until ingestion completes.

---

## Request Schema

### POST /internal/rag/ask

**Content-Type**: `application/json`

**Request Body**:

```json
{
  "query": "Why do I have a fine?",
  "role": "student",
  "user_id": 49,
  "intent": "explain_fine",
  "context": {}
}
```

### Field Definitions

| Field | Type | Required | Description | Constraints |
|-------|------|----------|-------------|-------------|
| `query` | string | ✅ | Natural language question or request | 1-1000 characters, non-empty after trim |
| `role` | enum | ✅ | User's role in the system | Must be one of: `student`, `teacher`, `library_worker`, `library_head`, `admin` |
| `user_id` | integer | ✅ | Database user ID for RBAC filtering | Must be ≥ 1 |
| `intent` | enum | ✅ | Chain selector for specialized reasoning | See [Intent Enum](#intent-enum) |
| `context` | object | ❌ | Optional additional metadata | Reserved for future use, default = `{}` |

### Intent Enum

| Intent | Category | Description | Allowed Roles |
|--------|----------|-------------|---------------|
| `question_answer` | General | General Q&A about library operations | All roles |
| `explain_situation` | General | Contextual explanation of user's situation | All roles |
| `generate_insights` | General | Generate insights from data patterns | `library_worker`, `library_head`, `admin` |
| `explain_fine` | User Assistance | Explain why user has a fine | `student`, `teacher` |
| `explain_renewal` | User Assistance | Explain renewal decision (allowed/blocked) | `student`, `teacher` |
| `prioritize_returns` | User Assistance | Suggest which books to return first | `student`, `teacher` |
| `summarize_history` | User Assistance | Summarize user's borrow history | `student`, `teacher` |
| `analyze_fine_hotspots` | Operations | Identify fine patterns by time/user/book | `library_worker`, `library_head`, `admin` |
| `explain_renewal_blockers` | Operations | Explain why renewals are failing | `library_worker`, `library_head`, `admin` |
| `summarize_overdue` | Operations | Summarize overdue trends | `library_worker`, `library_head`, `admin` |
| `assess_user_risk` | Operations | Assess user's risk of future fines | `library_worker`, `library_head`, `admin` |
| `analyze_fine_revenue` | Governance | Analyze fine revenue trends | `library_head`, `admin` |
| `analyze_policy_impact` | Governance | Assess policy change impact | `library_head`, `admin` |
| `summarize_audit` | Governance | Summarize audit log activity | `library_head`, `admin` |
| `analyze_rbac` | Governance | Analyze RBAC consistency | `admin` |

---

## Validation Rules

### Request Validation

1. **Schema Validation** (Pydantic)
   - All required fields must be present
   - Field types must match schema
   - Enum values must be valid
   - **Failure**: `422 Unprocessable Entity`

2. **Query Length**
   - Minimum: 1 character (after trimming)
   - Maximum: 1000 characters
   - **Failure**: `422 Unprocessable Entity`

3. **User ID**
   - Must be ≥ 1
   - **Failure**: `422 Unprocessable Entity`

4. **Request Body Size**
   - Maximum: 10KB
   - **Failure**: `413 Request Entity Too Large`

### RBAC Validation

Performed by `app/rag/api/dependencies.py::validate_role_intent()`

| Rule | Description | Error |
|------|-------------|-------|
| **Role-Intent Mismatch** | `student` cannot use governance intents | `403 Forbidden` |
| **Missing User ID** | User-specific intents require `user_id` | `400 Bad Request` |
| **Invalid Enum** | Role or intent not in allowed list | `422 Unprocessable Entity` |

**Example**: A `student` attempting `analyze_rbac` will receive `403 Forbidden`.

---

## RBAC Assumptions

### Backend Responsibilities

The RAG service **ASSUMES** the backend has:

1. **Authenticated the user** (session token validated)
2. **Authorized the request** (user allowed to access RAG)
3. **Provided correct `user_id` and `role`** (no spoofing)

### RAG Responsibilities

The RAG service **ENFORCES**:

1. **Role-Intent Validation**: Rejects disallowed role-intent combinations
2. **Retrieval-Level RBAC**: Filters documents by role + user_id at query time
3. **Metadata Filtering**: Applies `owner_id`, `table`, `visibility` filters

### Access Control Matrix

| Role | Accessible Data |
|------|----------------|
| `student` | Own borrow records, own fines, public policies, public books |
| `teacher` | Own borrow records, own fines, public policies, public books |
| `library_worker` | All borrow records, all fines (masked user data), all policies, all books |
| `library_head` | All operational data, policy management, audit summaries |
| `admin` | Full access including sensitive audit logs, RBAC changes |

**Implementation**: `app/rag/retrieval/rbac.py::get_rbac_filter()`

---

## Error Responses

### 400 Bad Request

**Cause**: Missing required field or invalid data format (not caught by Pydantic)

**Example**:

```json
{
  "detail": "user_id is required for user-specific intents"
}
```

---

### 403 Forbidden

**Cause**: Role not allowed for specified intent

**Example**:

```json
{
  "detail": "Role 'student' not allowed for intent 'analyze_rbac'"
}
```

---

### 413 Request Entity Too Large

**Cause**: Request body exceeds 10KB limit

**Example**:

```json
{
  "detail": "Request body too large"
}
```

---

### 422 Unprocessable Entity

**Cause**: Schema validation failure (Pydantic)

**Example**:

```json
{
  "detail": [
    {
      "type": "enum",
      "loc": ["body", "role"],
      "msg": "Input should be 'student', 'teacher', 'library_worker', 'library_head' or 'admin'",
      "input": "patron"
    }
  ]
}
```

---

### 500 Internal Server Error

**Cause**: LLM API failure, vector store error, or unexpected exception

**Example**:

```json
{
  "detail": "Error processing request: API timeout"
}
```

---

### 503 Service Unavailable

**Cause**: Vector store not loaded (readiness check failure)

**Example**:

```json
{
  "detail": "Vector store not loaded"
}
```

---

### 504 Gateway Timeout

**Cause**: Request execution exceeded 30 seconds

**Example**:

```json
{
  "detail": "Request timeout after 30 seconds"
}
```

---

## Timeout & Failure Behavior

### Request Timeout

**Limit**: 30 seconds per request

**Behavior**:

- Middleware enforces timeout using `asyncio.wait_for()`
- Returns `504 Gateway Timeout` if exceeded
- No partial results returned
- Backend should implement retry logic if needed

**Mitigation**:

- Reduce `k` (number of retrieved documents) in request
- Simplify query complexity
- Check LLM API latency

---

### LLM API Failure

**Causes**:

- Mistral AI API timeout
- Rate limiting (429)
- Service unavailable (503)

**Behavior**:

- Returns `500 Internal Server Error`
- Error message includes root cause
- No automatic retry (backend responsibility)

**Recommendation**: Backend should implement exponential backoff retry.

---

### Vector Store Not Loaded

**Causes**:

- Ingestion not yet run
- FAISS index file missing or corrupted
- Embedder initialization failure

**Behavior**:

- `/ready` returns `503 Service Unavailable`
- `/ask` returns empty context with `confidence: 0.0`
- LLM generates "No data available" response

**Mitigation**: Run ingestion script before starting service.

---

### MySQL Connection Failure (Ingestion)

**Causes**:

- Database unreachable during ingestion
- Invalid credentials
- Network partition

**Behavior**:

- Ingestion script logs error and exits
- Service continues with stale vector store data
- No impact on query processing (read-only)

**Mitigation**: Ensure database connectivity before ingestion.

---

### Empty Context (No Documents Found)

**Causes**:

- RBAC filtering excludes all documents
- Query has no semantic match in vector store
- User has no accessible data

**Behavior**:

- Retriever returns empty list
- LLM receives no context
- Response: `{"answer": "No data available", "sources": [], "confidence": 0.0}`

**Not an Error**: Expected behavior for inaccessible or non-existent data.

---

## Non-Goals

### What RAG Will NEVER Do

| Non-Goal | Rationale |
|----------|-----------|
| **Authentication** | Backend responsibility; RAG trusts provided `role` and `user_id` |
| **Authorization (user-level)** | Backend already authorized the request; RAG only enforces role-intent rules |
| **CRUD Operations** | RAG is read-only; write operations belong in backend |
| **Session Management** | Stateless service; no session storage |
| **Retries** | Backend responsibility; RAG fails fast |
| **Caching** | Backend can cache responses; RAG always queries fresh |
| **Rate Limiting** | API gateway responsibility |
| **Logging User Data** | PII not logged; only anonymized metrics |
| **Public Exposure** | Internal-only service; no public endpoints |
| **Data Validation (backend models)** | RAG validates request schema only, not business logic |
| **Multi-Tenancy** | Single-tenant service; one vector store per deployment |

---

## Response Schema

### Success Response (200 OK)

```json
{
  "answer": "You have a fine of $5 because book 'Clean Code' was returned 5 days late. The fine policy is $1/day for late returns.",
  "sources": [
    "borrow_49_2024",
    "fine_123",
    "policy_late_return"
  ],
  "confidence": 0.85,
  "intent": "explain_fine"
}
```

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `answer` | string | Generated natural language response |
| `sources` | array[string] | Document IDs used for context (for audit trail) |
| `confidence` | float | Model confidence score (0.0-1.0) |
| `intent` | string | Echo of request intent |

### Response Headers

| Header | Value | Description |
|--------|-------|-------------|
| `Content-Type` | `application/json` | JSON response |
| `X-Process-Time` | `0.342` | Request processing time in seconds |

---

## Example Requests

### 1. Student Fine Explanation

```bash
curl -X POST http://localhost:8001/internal/rag/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Why do I have a fine?",
    "role": "student",
    "user_id": 49,
    "intent": "explain_fine"
  }'
```

**Response**:

```json
{
  "answer": "You have a fine of $5 because...",
  "sources": ["borrow_49_2024", "fine_123"],
  "confidence": 0.85,
  "intent": "explain_fine"
}
```

---

### 2. Operations Hotspot Analysis

```bash
curl -X POST http://localhost:8001/internal/rag/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me fine patterns by time of year",
    "role": "library_worker",
    "user_id": 1,
    "intent": "analyze_fine_hotspots"
  }'
```

**Response**:

```json
{
  "answer": "Fine patterns show peaks in May (exam season) and December (holiday returns)...",
  "sources": ["fines_aggregate_2024", "borrow_patterns"],
  "confidence": 0.78,
  "intent": "analyze_fine_hotspots"
}
```

---

### 3. RBAC Violation (Student Attempting Governance)

```bash
curl -X POST http://localhost:8001/internal/rag/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Analyze RBAC consistency",
    "role": "student",
    "user_id": 49,
    "intent": "analyze_rbac"
  }'
```

**Response** (403 Forbidden):

```json
{
  "detail": "Role 'student' not allowed for intent 'analyze_rbac'"
}
```

---

## Service Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `RAG_HOST` | `0.0.0.0` | Bind address |
| `RAG_PORT` | `8001` | HTTP port (configurable to avoid conflicts) |
| `MISTRAL_API_KEY` | *required* | Mistral AI API key |
| `DB_HOST` | `localhost` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | *required* | MySQL username |
| `DB_PASSWORD` | *required* | MySQL password |
| `DB_NAME` | *required* | MySQL database name |

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Request Timeout** | 30s | Enforced by middleware |
| **Max Request Size** | 10KB | Body size limit |
| **Concurrency** | 100 | `limit_concurrency` setting |
| **Avg Response Time** | 2-5s | Depends on LLM API latency |
| **Vector Search** | <100ms | FAISS local index |
| **Embeddings** | <500ms | Mistral AI API |
| **LLM Generation** | 1-4s | Mistral AI API |

---

## Monitoring & Observability

### Metrics to Track

- **Request Count**: By intent, role, status code
- **Response Time**: P50, P95, P99 per intent
- **Error Rate**: 4xx vs 5xx by endpoint
- **LLM API Latency**: Embeddings vs generation
- **RBAC Rejections**: By role-intent combination
- **Empty Context Rate**: Queries with no retrieved docs

### Logging

- **Request ID**: For trace correlation
- **Role + Intent**: For access pattern analysis
- **Response Time**: For performance tuning
- **Error Messages**: For debugging (no PII)

---

## Security Considerations

### Trust Boundary

RAG service **TRUSTS** the backend API to:

- Authenticate users
- Authorize access to RAG
- Provide legitimate `user_id` and `role`

RAG service **ENFORCES**:

- Role-intent validation
- Retrieval-level RBAC
- Request size limits

### No Authentication

- No token validation in RAG
- Assumes internal network security
- Backend must validate sessions

### No Public Exposure

- Service bound to internal network
- No HTTPS termination (handled by API gateway)
- No CORS for public origins

---

## Versioning

**Current Version**: 1.0.0

**Versioning Strategy**: Semantic versioning (MAJOR.MINOR.PATCH)

- **MAJOR**: Breaking API changes (request/response schema)
- **MINOR**: New intents, new chains, backward-compatible features
- **PATCH**: Bug fixes, performance improvements

---

## Support & Contact

For issues or questions:

- **Internal Documentation**: [README.md](../README.md)
- **Architecture Diagrams**: [docs/diagrams/](../docs/diagrams/)
- **Code Repository**: Internal GitLab/GitHub

---

**Document Status**: ✅ Approved for Production  
**Effective Date**: December 30, 2025
