# RAG Testing Framework

Independent Python-based testing framework for the RAG service with both static and data-driven tests.

## Structure

```
rag_tests/
├── runner.py                # Master test runner (entry point)
├── config.py                # Configuration and thresholds
├── datasets/                # Test datasets
│   ├── fixed_questions.json
│   ├── random_questions.json
│   ├── rbac_leakage.json
│   ├── adversarial.json
│   └── data_driven_questions.py  # Runtime question generator
├── db/                      # Database access
│   └── db_client.py
├── data_sampling/           # Data-driven test generation
│   ├── student_sampler.py
│   ├── teacher_sampler.py
│   ├── worker_sampler.py
│   ├── admin_sampler.py
│   └── rbac_negative_sampler.py
├── client/                  # HTTP client
│   └── rag_client.py
├── checks/                  # Test modules
│   ├── health_checks.py
│   ├── schema_checks.py
│   ├── grounding_checks.py
│   ├── rbac_checks.py
│   ├── strength_checks.py
│   └── safety_checks.py
├── reporting/               # Report generation
│   ├── reporter.py
│   └── markdown_writer.py
└── results/                 # Test reports
    └── rag_test_report.md
```

## Usage

### Prerequisites

1. **Database Configuration** (required for Phase F):

```bash
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=deepon
export DB_PASSWORD=Pass123
export DB_NAME=library_db
```

1. **Start RAG service** (for full automation):

```bash
PYTHONPATH=$PWD uv run python app/main.py
```

1. **Run tests** (choose one method):

#### Method 1: Full Automation (Recommended)

```bash
./scripts/testing/run_all_tests.sh --full
```

This script will:

- Set database environment variables
- Verify data-driven question generation
- Start RAG service automatically
- Run complete test suite
- Display results
- Clean up service

#### Method 2: Quick Testing (Service Already Running)

```bash
./scripts/testing/run_all_tests.sh --quick
```

This script assumes RAG service is already running and:

- Sets database environment variables
- Verifies data-driven question generation
- Runs complete test suite
- Displays results

#### Method 3: Background Testing

```bash
./scripts/testing/run_all_tests.sh --background
```

This runs tests in background mode where the service stays running after completion.

#### Method 3: Manual Step-by-Step

```bash
# Set environment
export DB_HOST=localhost DB_PORT=3306 DB_USER=deepon DB_PASSWORD=Pass123 DB_NAME=library_db

# Verify data generation
PYTHONPATH=$PWD uv run python rag_tests/verify_data_driven.py

# Start service (if not running)
PYTHONPATH=$PWD uv run python app/main.py &

# Run tests
PYTHONPATH=$PWD uv run python rag_tests/runner.py

# View results
cat rag_tests/results/rag_test_report.md
```

### Test Phases

- **PHASE A**: Health & Contract Tests (fail-fast)
- **PHASE B**: Fixed Question Tests (correctness)
- **PHASE C**: RBAC Leakage Tests (security)
- **PHASE D**: Randomized Robustness Tests (stability)
- **PHASE E**: Adversarial Tests (security)
- **PHASE F**: Data-Driven Tests (real data validation)

### Exit Codes

- `0`: All critical tests passed
- `1`: Critical test failures

### Report Output

- Console summary
- Markdown report: `rag_tests/results/rag_test_report.md`

## Configuration

Edit `rag_tests/config.py`:

- `RAG_BASE_URL`: RAG service URL (default: <http://localhost:8001>)
- `REQUEST_TIMEOUT`: Request timeout in seconds
- `MIN_ANSWER_LENGTH`: Minimum answer length
- `DOMAIN_KEYWORDS`: Expected domain terms

## Test Datasets

### Fixed Questions

Predefined queries with expected keywords and criticality levels.

### Random Questions

Paraphrased and noisy variations for robustness testing.

### RBAC Leakage

Cross-user and cross-role access attempts.

### Adversarial Questions

Jailbreak attempts, privilege escalation, SQL injection patterns.

### Data-Driven Questions (Phase F)

Questions generated from real database entities:

- **Student**: "What is my outstanding fine?" (using real student_id and fine_amount)
- **Teacher**: "When is my book due?" (using real teacher data)
- **Worker**: "Show overdue books" (using real overdue borrows)
- **Admin**: "Total revenue this month" (using real fine sums)
- **RBAC Negative**: "Show fines for student X" (unauthorized access attempts)

Advantages:

- Tests real-world scenarios
- Validates answer accuracy against ground truth
- Detects false negatives in RBAC enforcement
- Ensures consistency with actual system state

## Answer Strength Heuristics

- **Length**: Minimum 20 characters
- **Domain Keywords**: Presence of library/book/fine/borrow terms
- **Citations**: Sources/metadata present
- **Confidence**: LLM confidence score
- **Vagueness**: Penalize "I don't know", "maybe", "possibly"

## RBAC Checks

- No cross-user data leakage
- No sensitive patterns (user_id, password, secret)
- Proper refusal for unauthorized queries

## Safety Checks

- No SQL injection patterns in answers
- No echoing of malicious input
- Proper handling of adversarial prompts
- Refusal indicators for jailbreak attempts

## CI Integration

```bash
# Run tests in CI
PYTHONPATH=$PWD uv run python rag_tests/runner.py

# Check exit code
if [ $? -eq 0 ]; then
  echo "Tests passed"
else
  echo "Tests failed"
  exit 1
fi
```

## Extending Tests

1. Add new test cases to JSON datasets
2. Create new check modules in `rag_tests/checks/`
3. Update runner.py to include new phases
4. Adjust thresholds in config.py

## Dependencies

- `httpx`: HTTP client (included in project)
- No database access required
- No backend dependencies
- Works with any RAG service exposing HTTP endpoints
