# Library RAG Service

A production-grade internal RAG (Retrieval-Augmented Generation) service for the library management system, providing secure, RBAC-aware document retrieval, contextual reasoning, and operational intelligence.

## Overview

The Library RAG Service is a **standalone HTTP microservice** that provides intelligent query answering, fine explanation, renewal decision logic, operational insights, and governance analytics for the library management system. It operates independently from the main backend API and enforces role-based access control at the retrieval level.

### Why Separate from Backend?

- **Isolation**: RAG service has distinct dependencies (vector stores, LLM APIs, embeddings) that would bloat the main backend
- **Scalability**: Can be scaled independently based on query load
- **Security**: RBAC enforcement happens at retrieval time, preventing data leakage
- **Maintainability**: Clear separation of concerns - backend handles CRUD, RAG handles intelligence
- **Performance**: Async LLM calls don't block backend transactions

### Key Capabilities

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

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Backend API (Port 8000)                 │
│  - User authentication & session management                 │
│  - CRUD operations (books, borrows, fines)                  │
│  - HTTP client to RAG service                               │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP POST /internal/rag/ask
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   RAG Service (Port 8001)                   │
├─────────────────────────────────────────────────────────────┤
│  API Layer        → /internal/rag/ask, /health, /ready      │
│  Chains Layer     → Q&A, Explain, Insights, Governance, Ops │
│  Retrieval Layer  → RBAC filtering + vector search          │
│  Ingestion Layer  → MySQL sync + embeddings + chunking      │
│  Data Sources     → MySQL reader + vector store             │
└─────────────────────────────────────────────────────────────┘
                 │
                 ├─→ MySQL (live data)
                 └─→ FAISS (embedded chunks)
```

### Architecture Diagrams

- [Runtime Workflow](docs/diagrams/images/rag_workflow.png)
- [System Architecture](docs/diagrams/images/rag_architecture.png)
- [Deployment Context](docs/diagrams/images/rag_deployment_view.png)

### Directory Structure

```
app/
├── main.py                   # FastAPI server entry point
├── rag/
│   ├── api/                  # HTTP endpoints & schemas
│   │   ├── router.py         # /ask, /health, /ready
│   │   ├── schemas.py        # Request/response models
│   │   └── dependencies.py   # RBAC validation
│   ├── chains/               # LLM reasoning chains
│   │   ├── qa_chain.py       # General Q&A
│   │   ├── explanation_chain.py
│   │   ├── insight_chain.py
│   │   ├── governance.py
│   │   ├── ops_intelligence.py
│   │   └── user_assistance.py
│   ├── retrieval/            # RBAC-aware retrieval
│   │   ├── retriever.py      # Vector search
│   │   └── rbac.py           # Role filters
│   ├── ingestion/            # MySQL → Vector store
│   │   ├── embedder.py       # Mistral embeddings
│   │   ├── chunker.py        # Text splitting
│   │   └── sync_manager.py   # Incremental updates
│   ├── data_sources/         # MySQL readers
│   │   ├── mysql_reader.py
│   │   └── serializers/      # Entity → text
│   ├── prompts/              # Chain-specific prompts
│   ├── config/               # Settings & env vars
│   └── vector_store/         # FAISS index storage
└── ingest.py                 # Manual ingestion script
```

## Running the Service

### Prerequisites

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Set environment variables
export MISTRAL_API_KEY="your_mistral_api_key"
export DB_HOST="localhost"
export DB_PORT=3306
export DB_USER="library_user"
export DB_PASSWORD="secure_password"
export DB_NAME="library_db"
export RAG_HOST="0.0.0.0"       # Optional, defaults to 0.0.0.0
export RAG_PORT=8001             # Optional, defaults to 8001
```

### Start Service

```bash
cd /path/to/rag-doc-assistant
PYTHONPATH=$PWD uv run python app/main.py
```

**Output**:

```
Starting RAG service on 0.0.0.0:8001
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8001
```

### Ingestion (One-Time or Periodic)

```bash
PYTHONPATH=$PWD uv run python -m app.rag.ingest
```

This syncs MySQL data into the vector store with incremental cursor tracking.

## Health & Readiness Checks

### Liveness Check

```bash
curl http://localhost:8001/internal/rag/health
```

**Response** (200 OK):

```json
{"status": "ok", "version": "1.0.0"}
```

### Readiness Check

```bash
curl http://localhost:8001/internal/rag/ready
```

**Response** (200 OK if vector store loaded):

```json
{"status": "ready", "version": "1.0.0"}
```

**Response** (503 Service Unavailable if not ready):

```json
{"detail": "Vector store not loaded"}
```

## Failure Behavior

### Request Size Limit Exceeded

**Scenario**: Request body > 10KB  
**Response**: `413 Request Entity Too Large`  

```json
{"detail": "Request body too large"}
```

### Request Timeout

**Scenario**: Request execution > 30 seconds  
**Response**: `504 Gateway Timeout`  

```json
{"detail": "Request timeout after 30 seconds"}
```

### RBAC Violation

**Scenario**: Student attempts governance query  
**Response**: `403 Forbidden`  

```json
{"detail": "Role 'student' not allowed for intent 'analyze_rbac'"}
```

### Vector Store Not Loaded

**Scenario**: Query before ingestion completes  
**Response**: `500 Internal Server Error` (graceful degradation)  
**Behavior**: Returns empty context, LLM responds with "No data available"

### MySQL Connection Failure

**Scenario**: Database unreachable during ingestion  
**Response**: Ingestion script logs error and exits  
**Behavior**: Service continues with stale vector store data

### LLM API Failure

**Scenario**: Mistral AI API timeout or rate limit  
**Response**: `500 Internal Server Error`  

```json
{"detail": "Error processing request: API timeout"}
```

## Production Considerations

### Security

- **No authentication**: Assumes internal network / service mesh security
- **RBAC enforced**: All retrieval filtered by role + user_id
- **No PII logging**: Query content not logged in production mode

### Performance

- **Concurrency**: Thread-safe singleton pattern for embedder
- **Timeouts**: 30s request timeout prevents resource exhaustion
- **Connection pooling**: MySQL connections managed by connection pool

### Scalability

- **Stateless**: No session storage, horizontal scaling supported
- **Async**: FastAPI async handlers for non-blocking I/O
- **Read-heavy**: Vector search optimized for concurrent reads

### Monitoring

- **Health endpoint**: Kubernetes liveness probe
- **Ready endpoint**: Kubernetes readiness probe
- **Process time header**: `X-Process-Time` in every response

## Dependencies

Managed via `pyproject.toml` and `uv`:

- **fastapi**: HTTP framework
- **uvicorn**: ASGI server
- **langchain**: Chain orchestration
- **langchain-mistralai**: Mistral AI integration
- **faiss-cpu**: Vector similarity search
- **pymysql**: MySQL connector
- **pydantic**: Data validation

Install all:

```bash
uv sync
```

## Development

### Run Tests

#### Full Automated Testing (Recommended)

```bash
# Complete testing workflow with service management
./scripts/testing/run_all_tests.sh --full
```

#### Quick Testing (Service Already Running)

```bash
# Run tests when service is already started
./scripts/testing/run_all_tests.sh --quick
```

#### Background Testing

```bash
# Run tests in background mode (service stays running)
./scripts/testing/run_all_tests.sh --background
```

#### Manual Testing

```bash
# Set database environment
export DB_HOST=localhost DB_PORT=3306 DB_USER=deepon DB_PASSWORD=Pass123 DB_NAME=library_db

# Verify data-driven question generation
PYTHONPATH=$PWD uv run python rag_tests/verify_data_driven.py

# Start service (if needed)
PYTHONPATH=$PWD uv run python app/main.py &

# Run complete test suite
PYTHONPATH=$PWD uv run python rag_tests/runner.py

# View results
cat rag_tests/results/rag_test_report.md
```

#### Unit Tests

```bash
# Basic unit tests
uv run pytest tests/
```

### Debug Chains

```bash
# Debug individual chains
PYTHONPATH=$PWD uv run python app/rag/debug/test_governance.py
PYTHONPATH=$PWD uv run python app/rag/debug/test_ops_insights.py
```

### Verify Embeddings

```bash
PYTHONPATH=$PWD uv run python scripts/verify_embeddings.py
```

## License

Internal use only - Library Management System

- **QA Chain**: LangChain LCEL chain orchestrating retrieval and generation

### AI Services

- **Mistral AI Embeddings**: Cloud API for semantic vector generation
- **Mistral AI LLM**: Cloud API for deterministic text generation

### UI Layer

- **Streamlit Interface**: Thin client handling user interaction and display

## Embedding Strategy

### Model Selection: mistral-embed

- **Rationale**: Optimized for semantic similarity in retrieval tasks, providing high-quality vector representations for document chunks and queries
- **Cloud Deployment**: Eliminates local GPU requirements, ensures consistency across deployments
- **Performance Characteristics**:
  - **Strengths**: Superior semantic understanding compared to general-purpose embeddings
  - **Trade-offs**: API-dependent latency, per-request costs, document content sent to cloud

### Implementation Details

- **Batch Processing**: Documents embedded once and cached in FAISS
- **Dimensionality**: Fixed vector size optimized for FAISS indexing
- **Persistence**: Embeddings stored locally to avoid re-computation

## Vector Storage

### FAISS Implementation

- **Index Type**: L2 distance-based similarity search optimized for high-dimensional vectors
- **Persistence**: Index saved to `vector_store/` directory for reuse across sessions
- **Memory Management**: CPU-based operation with AVX2 optimizations
- **Scalability**: Efficient for thousands of document chunks in production workloads

### Why FAISS?

- **Performance**: Sub-millisecond retrieval for similarity search
- **Accuracy**: Cosine similarity provides reliable semantic matching
- **Resource Efficiency**: No GPU required, minimal memory footprint
- **Ecosystem Integration**: Native LangChain support via `langchain-community`

## Retrieval Strategy

### Similarity Search Configuration

- **Top-k Selection**: Retrieves 4 most similar chunks to balance context depth and LLM token limits
- **Similarity Metric**: Cosine similarity between query and document embeddings
- **Metadata Preservation**: Source filename, page number, and chunk index maintained for attribution

### Design Rationale

- **Context Window Optimization**: k=4 provides sufficient context without exceeding LLM input limits
- **Relevance Filtering**: Similarity threshold ensures only pertinent information retrieved
- **Determinism**: Consistent results for identical queries across sessions

## Prompting Strategy

### System Prompt Design

```
You are a helpful assistant that answers questions based only on the provided context.
Do not hallucinate or make up information.
If the answer is not in the context, say "I don't know".
```

### Anti-Hallucination Mechanisms

- **Context Restriction**: Explicit instruction to use only provided information
- **Fallback Response**: Standardized "I don't know" for out-of-scope queries
- **Source Attribution**: Retrieved chunks included in prompt for traceability

### Prompt Structure

- **System Instructions**: Grounding rules and behavioral constraints
- **Context Section**: Retrieved document chunks with metadata
- **User Query**: Original question for focused response

## LLM Generation

### Model Configuration: mistral-large-latest

- **Selection Criteria**: High-performance model balancing capability and cost
- **Temperature Setting**: 0 for deterministic outputs and reproducible results
- **Context Window**: Sufficient for retrieved chunks + query + generation

### Generation Parameters

- **Determinism**: Zero temperature eliminates randomness in responses
- **Max Tokens**: Configured to prevent excessive output while allowing complete answers
- **Stop Sequences**: None - relies on natural response completion

### Quality Assurance

- **Grounded Responses**: Model constrained to context-only information
- **Consistency**: Identical inputs produce identical outputs
- **Error Handling**: API failures gracefully handled with user feedback

## How to Run

### Prerequisites

- Python 3.11+
- Mistral AI API key ([sign up](https://mistral.ai/))
- uv package manager: `curl -LsSf https://astral.sh/uv/install.sh | sh`

### Setup Steps

1. Clone repository and navigate to project directory
2. Install dependencies: `uv sync`
3. Configure environment: Create `.env` with `MISTRAL_API_KEY=your_key`
4. Add documents: Place PDF/TXT files in `data/raw/`
5. Launch application: `uv run streamlit run app/main.py`

### Runtime Behavior

- **Initial Load**: Documents processed and embedded (one-time operation)
- **Query Processing**: Each question triggers embedding, retrieval, and generation
- **Caching**: Vector store persists across sessions for fast subsequent loads

## Verification & Health Checks

### Production Readiness Script

```bash
uv run python3 scripts/verify_production.py
```

Validates environment, dependencies, API connectivity, and data pipeline integrity.

### Component Testing Scripts

- **`verify_rag_system.py`**: End-to-end pipeline testing with sample queries
- **`verify_embeddings.py`**: Vector store creation and persistence validation

### Health Check Indicators

- **Success**: All components initialize, embeddings generate, retrieval succeeds, answers grounded
- **Failure Modes**: API key invalid, network issues, corrupted vector store, missing documents

## Design Principles

### Separation of Concerns

- **Modular Architecture**: Each component (ingestion, embedding, retrieval, generation) isolated
- **Single Responsibility**: Modules handle one aspect of the RAG pipeline
- **Interface Contracts**: Clear APIs between components for maintainability

### Determinism & Reproducibility

- **Fixed Parameters**: Embedding models, similarity thresholds, generation settings
- **Seed Control**: No random elements in processing pipeline
- **Version Pinning**: Dependencies locked for consistent behavior

### Production Safety

- **Error Handling**: Comprehensive exception catching with user-friendly messages
- **Logging**: Structured logging for debugging and monitoring
- **Validation**: Input validation and sanity checks throughout pipeline

### Performance Optimization

- **Caching**: Vector store persistence avoids redundant embedding
- **Batch Processing**: Document ingestion optimized for throughput
- **Resource Management**: Memory-efficient operations for scalability

## Extension Points

### Provider Switching

- **LLM Alternatives**: OpenAI, Anthropic, or local models via LangChain abstractions
- **Embedding Options**: Different embedding models or hybrid local/cloud approaches
- **Vector Stores**: Pinecone, Weaviate, or other vector databases

### Advanced RAG Patterns

- **Multi-Query Retrieval**: Generate multiple query variations for broader retrieval
- **Re-ranking**: Use cross-encoders to improve retrieval relevance
- **Query Expansion**: Expand queries using LLM for better semantic matching

### Evaluation & Monitoring

- **RAGAS Integration**: Automated evaluation of answer quality and faithfulness
- **Logging & Analytics**: Query performance metrics and user interaction tracking
- **A/B Testing**: Compare different retrieval or generation configurations

### API Integration

- **FastAPI Backend**: REST API for programmatic access to QA functionality
- **Batch Processing**: Asynchronous document processing for large corpora
- **Webhook Support**: Real-time notifications for processing completion
