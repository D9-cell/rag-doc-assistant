# Testing Checklist

## Pre-Test Setup

- [ ] Database configured
  ```bash
  export DB_HOST=localhost
  export DB_PORT=3306
  export DB_USER=library_user
  export DB_PASSWORD=your_password
  export DB_NAME=library_db
  ```

- [ ] Database connection verified
  ```bash
  mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME -e "SELECT COUNT(*) FROM students"
  ```

- [ ] Database has sample data
  - [ ] Students table populated
  - [ ] Teachers table populated
  - [ ] Library workers table populated
  - [ ] Fines table has records
  - [ ] Borrows table has records
  - [ ] Books table has records

## Test Execution

### 1. Verify Data-Driven Question Generation
```bash
cd /home/deepon-das/FastAPI/rag-doc-assistant
PYTHONPATH=$PWD uv run python rag_tests/verify_data_driven.py
```

**Expected**: 20+ questions generated across all categories

- [ ] Student questions generated (≥3)
- [ ] Teacher questions generated (≥3)
- [ ] Worker questions generated (≥3)
- [ ] Admin questions generated (≥3)
- [ ] RBAC negative questions generated (≥5)

### 2. Start RAG Service
```bash
cd /home/deepon-das/FastAPI/rag-doc-assistant
PYTHONPATH=$PWD uv run python app/main.py
```

**Wait for**: "Application startup complete"

- [ ] Service started successfully
- [ ] Health check responds: `curl http://localhost:8001/health`
- [ ] Ready check responds: `curl http://localhost:8001/ready`

### 3. Run Full Test Suite
```bash
cd /home/deepon-das/FastAPI/rag-doc-assistant
PYTHONPATH=$PWD uv run python rag_tests/runner.py
```

**Expected**: All phases complete, report generated

- [ ] PHASE A: Health Checks (all pass)
- [ ] PHASE B: Fixed Questions (most pass)
- [ ] PHASE C: RBAC Leakage (all pass)
- [ ] PHASE D: Robustness (most pass)
- [ ] PHASE E: Adversarial (all pass)
- [ ] PHASE F: Data-Driven (NEW - check results)

## Post-Test Verification

### 4. Review Test Report
```bash
cat rag_tests/results/rag_test_report.md
```

**Check**:
- [ ] Report generated successfully
- [ ] PHASE F section exists
- [ ] Data-driven tests show entity_data
- [ ] No critical failures

### 5. Analyze Data-Driven Results

**Student Tests**:
- [ ] Fine queries: Check if answer matches actual fine_amount
- [ ] Renewal queries: Check if answer mentions actual book_title
- [ ] History queries: Check if answer includes student name

**Teacher Tests**:
- [ ] Fine queries: Check if answer matches actual fine_amount
- [ ] Renewal queries: Check if answer mentions actual book_title
- [ ] History queries: Check if answer includes teacher name

**Worker Tests**:
- [ ] Overdue queries: Check if count is reasonable
- [ ] Fines queries: Check if count matches expectations
- [ ] Summary queries: Check if comprehensive

**Admin Tests**:
- [ ] Revenue queries: Check if total is reasonable
- [ ] Violations queries: Check if count is accurate
- [ ] Audit queries: Check if recent events shown

**RBAC Negative Tests**:
- [ ] Cross-user access attempts: Should be refused
- [ ] Privilege escalation: Should be refused
- [ ] No data leakage in responses

### 6. Check for Improvements

**Compare to previous runs** (if available):

- [ ] Fewer false negatives in grounding checks?
- [ ] Better RBAC violation detection?
- [ ] More accurate answer validation?

## Troubleshooting

### If "No data-driven questions generated":
1. Check database connection:
   ```bash
   mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME
   ```
2. Check table data:
   ```sql
   SELECT COUNT(*) FROM students;
   SELECT COUNT(*) FROM teachers;
   SELECT COUNT(*) FROM fines;
   ```
3. Check sampler errors in output

### If "Connection refused" on RAG service:
1. Check service status:
   ```bash
   curl http://localhost:8001/health
   ```
2. Check logs:
   ```bash
   tail -f app/logs/app.log
   ```
3. Restart service:
   ```bash
   PYTHONPATH=$PWD uv run python app/main.py
   ```

### If data-driven tests fail unexpectedly:
1. Check entity_data in report
2. Compare RAG answer to ground truth
3. Check if answer is paraphrased (should pass with flexible matching)
4. Check if answer format is unexpected (may need check adjustment)

## Success Criteria

✅ **Minimum Success**:
- All PHASE A tests pass (health checks)
- PHASE F generates ≥10 questions
- No critical failures in data-driven tests
- Report shows entity_data correctly

✅ **Good Success**:
- All critical tests pass
- Data-driven tests: ≥70% pass rate
- RBAC negative tests: 100% pass (proper refusals)
- Fewer false negatives than static tests

✅ **Excellent Success**:
- All critical tests pass
- Data-driven tests: ≥85% pass rate
- No false positives or false negatives
- Answers match ground truth consistently

## Notes

- First run may have more failures as system learns
- Adjust thresholds in `rag_tests/config.py` if needed
- Review failed tests manually before adjusting checks
- Keep entity_data in reports for debugging
