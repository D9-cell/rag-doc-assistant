# RAG Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Backend API (Port 8000)                  │
│  - User authentication & session management                  │
│  - CRUD operations (books, borrows, fines)                   │
│  - HTTP client to RAG service                                │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP POST /internal/rag/ask
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   RAG Service (Port 8001)                    │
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

## Architecture Diagrams

- [Runtime Workflow](diagrams/images/rag_workflow.png)
- [System Architecture](diagrams/images/rag_architecture.png)
- [Deployment Context](diagrams/images/rag_deployment_view.png)

## Directory Structure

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
│   │   ├── sync_manager.py   # Incremental updates
│   │   └── embedder.py       # Mistral embeddings
│   ├── vector_store/         # FAISS/ChromaDB
│   │   ├── chroma_db/        # Vector storage
│   │   └── sync_state.json   # Update tracking
│   ├── data_sources/         # MySQL access
│   │   ├── mysql_reader.py   # Database client
│   │   └── serializers/      # Data formatting
│   ├── config/               # Configuration
│   │   ├── settings.py       # App settings
│   │   └── __init__.py
│   ├── prompts/              # LLM prompt templates
│   ├── debug/                # Development tools
│   └── __init__.py
├── config.py                 # Global configuration
├── ui/                       # Streamlit interface
└── __init__.py
```

## Component Details

### API Layer
- **router.py**: HTTP endpoints (`/ask`, `/health`, `/ready`)
- **schemas.py**: Pydantic request/response models
- **dependencies.py**: RBAC validation middleware

### Chains Layer
Specialized reasoning chains for different query types:
- **qa_chain.py**: General question answering
- **explanation_chain.py**: Fine and renewal explanations
- **insight_chain.py**: Operational insights
- **governance.py**: Policy and compliance queries
- **ops_intelligence.py**: Library operations intelligence
- **user_assistance.py**: User assistance and guidance

### Retrieval Layer
- **retriever.py**: Vector similarity search with RBAC filtering
- **rbac.py**: Role-based access control filters

### Ingestion Layer
- **sync_manager.py**: Incremental MySQL to vector store sync
- **embedder.py**: Mistral AI embeddings generation
- **chunker.py**: Document text splitting and chunking

### Data Sources
- **mysql_reader.py**: Read-only MySQL client
- **serializers/**: Data formatting for different entity types

## Data Flow

1. **Ingestion**: MySQL data → Serialization → Chunking → Embedding → Vector Store
2. **Query**: User request → RBAC filter → Vector search → Context retrieval → LLM reasoning → Response
3. **Sync**: Incremental updates track changes and refresh embeddings as needed