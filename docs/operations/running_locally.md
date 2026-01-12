# Running Locally

## Prerequisites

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

## Start Service

```bash
cd /path/to/rag-doc-assistant
PYTHONPATH=$PWD uv run python app/main.py
```

**Output**:

```Starting RAG service on 0.0.0.0:8001
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8001
```

## Initial Data Ingestion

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

**Response** (200 OK):

```json
{"status": "ready", "version": "1.0.0"}
```

## Testing the Service

### Quick Test

```bash
./scripts/testing/run_all_tests.sh --quick
```

### Full Test Suite

```bash
./scripts/testing/run_all_tests.sh --full
```

### Background Testing

```bash
./scripts/testing/run_all_tests.sh --background
```

## Development Workflow

1. **Start Database**: Ensure MySQL is running with library_db
2. **Set Environment**: Export required environment variables
3. **Initial Ingestion**: Run data ingestion once
4. **Start Service**: Launch the RAG service
5. **Test**: Run test suite to verify functionality
6. **Develop**: Make changes and restart service as needed

## Environment Variables Reference

| Variable          | Description         | Default   | Required |
|-------------------|---------------------|-----------|----------|
| `MISTRAL_API_KEY` | Mistral AI API key  | -         | Yes      |
| `DB_HOST`         | MySQL host          | localhost | No       |
| `DB_PORT`         | MySQL port          | 3306      | No       |
| `DB_USER`         | MySQL username      | -         | Yes      |
| `DB_PASSWORD`     | MySQL password      | -         | Yes      |
| `DB_NAME`         | MySQL database name | -         | Yes      |
| `RAG_HOST`        | Service bind address| 0.0.0.0   | No       |
| `RAG_PORT`        | Service port        | 8001      | No       |

## Troubleshooting

See [troubleshooting.md](troubleshooting.md) for common issues and solutions.
