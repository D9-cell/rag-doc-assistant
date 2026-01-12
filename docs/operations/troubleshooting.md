# Troubleshooting

## Common Issues & Solutions

### Service Won't Start

**Symptoms**: `uv run python app/main.py` fails to start

**Possible Causes & Solutions**:

1. **Missing Environment Variables**

   ```bash
   # Check required variables are set
   echo $MISTRAL_API_KEY  # Should not be empty
   echo $DB_HOST $DB_USER $DB_PASSWORD $DB_NAME
   ```

2. **Database Connection Issues**

   ```bash
   # Test database connection
   mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME -e "SELECT 1"
   ```

3. **Port Already in Use**

   ```bash
   # Check if port 8001 is available
   lsof -i :8001
   # Kill conflicting process or change RAG_PORT
   ```

4. **Dependencies Not Installed**

   ```bash
   # Reinstall dependencies
   uv sync
   ```

### Health Check Fails

**Symptoms**: `curl http://localhost:8001/health` returns error

**Solutions**:

1. **Service Not Started**

   ```bash
   # Check if service is running
   ps aux | grep "python app/main.py"
   ```

2. **Database Issues**

   ```bash
   # Test database connectivity
   mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME -e "SELECT COUNT(*) FROM students"
   ```

### Query Returns Empty Results

**Symptoms**: RAG queries return "No data available" or empty answers

**Possible Causes**:

1. **No Data Ingestion**

   ```bash
   # Run initial data ingestion
   PYTHONPATH=$PWD uv run python -m app.rag.ingest
   ```

2. **Vector Store Empty**

   ```bash
   # Check vector store exists
   ls -la app/rag/vector_store/chroma_db/
   ```

3. **RBAC Filtering Too Restrictive**
   - Check user role and permissions
   - Verify user_id is correct
   - Test with admin role for debugging

### Tests Fail

**Symptoms**: `./scripts/testing/run_all_tests.sh` reports failures

**Common Issues**:

1. **Service Not Running**

   ```bash
   # For --quick mode, ensure service is started
   PYTHONPATH=$PWD uv run python app/main.py &
   ```

2. **Database Not Populated**

   ```bash
   # Check database has test data
   mysql -h $DB_HOST -u $DB_USER -p$DB_PASSWORD $DB_NAME -e "SELECT COUNT(*) FROM students"
   ```

3. **Environment Variables**

   ```bash
   # Ensure test environment matches service environment
   export DB_HOST=localhost DB_PORT=3306 DB_USER=deepon DB_PASSWORD=Pass123 DB_NAME=library_db
   ```

### LLM API Issues

**Symptoms**: Queries fail with API-related errors

**Solutions**:

1. **Invalid API Key**

   ```bash
   # Verify Mistral API key
   curl -H "Authorization: Bearer $MISTRAL_API_KEY" https://api.mistral.ai/v1/models
   ```

2. **Rate Limiting**
   - Wait and retry
   - Check Mistral AI dashboard for usage limits

3. **Network Issues**

   ```bash
   # Test connectivity to Mistral API
   curl -I https://api.mistral.ai/
   ```

### Performance Issues

**Symptoms**: Slow response times or timeouts

**Possible Causes**:

1. **Large Vector Store**
   - Consider rebuilding with smaller chunks
   - Check available RAM

2. **Database Slow Queries**

   ```sql
   -- Check slow queries in MySQL
   SHOW PROCESSLIST;
   ```

3. **High Load**
   - Reduce concurrent requests
   - Consider horizontal scaling

### Data Sync Issues

**Symptoms**: New data not appearing in responses

**Solutions**:

1. **Re-run Ingestion**

   ```bash
   PYTHONPATH=$PWD uv run python -m app.rag.ingest
   ```

2. **Check Sync State**

   ```bash
   cat app/rag/vector_store/sync_state.json
   ```

3. **Force Full Rebuild**

   ```bash
   rm -rf app/rag/vector_store/chroma_db/
   PYTHONPATH=$PWD uv run python -m app.rag.ingest
   ```

## Debug Mode

Enable detailed logging for troubleshooting:

```bash
export PYTHONPATH=$PWD
export LOG_LEVEL=DEBUG
uv run python app/main.py
```

## Getting Help

1. Check the [QA Checklist](testing/qa_checklist.md)
2. Review [test execution reports](../reports/test_execution_report.md)
3. Check application logs for error details
4. Verify all prerequisites in [running locally](running_locally.md)
