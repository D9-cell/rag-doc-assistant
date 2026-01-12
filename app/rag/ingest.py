import logging
import sys
from app.rag.config import settings
from app.rag.data_sources import MySQLReader
from app.rag.data_sources.serializers import books, borrow, fines, policies, audit
from app.rag.ingestion import Chunker, SyncManager
from app.rag.ingestion.embedder import get_embedder

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_table_name(reader, candidates):
    """
    Tries to find which of the candidate table names exists in the DB.
    """
    for name in candidates:
        try:
            reader.execute_query(f"SELECT 1 FROM {name} LIMIT 1")
            return name
        except Exception:
            continue
    return None

def ingest():
    logger.info("Starting ingestion pipeline...")
    reader = MySQLReader()
    embedder = get_embedder()
    sync_manager = SyncManager(settings.VECTOR_STORE_DIR)
    chunker = Chunker()

    # Define tasks mapping: Task Name -> {Candidates, Serializer}
    # Using candidates to handle singular/plural naming conventions
    tasks_config = [
        {
            "name": "books",
            "candidates": ["book", "books"],
            "serializer": books.serialize_book,
            "cursor_field": "created_at"
        },
        {
            "name": "book_copies",
            "candidates": ["book_copy", "book_copies"],
            "serializer": books.serialize_book_copy,
            "cursor_field": "created_at"
        },
        {
            "name": "borrow_transactions",
            "candidates": ["book_issue", "borrow_transactions", "issues"],
            "serializer": borrow.serialize_borrow_transaction,
            "cursor_field": "issued_at" 
        },
        {
            "name": "fines",
            "candidates": ["fine", "fines"],
            "serializer": fines.serialize_fine,
            "cursor_field": "created_at"
        },
        {
            "name": "system_configs",
            "candidates": ["library_policy", "system_configs", "policies"],
            "serializer": policies.serialize_system_config,
            "cursor_field": "created_at" 
        },
        {
            "name": "audit_logs",
            "candidates": ["audit_log", "audit_logs"],
            "serializer": audit.serialize_audit_log_summary,
            "cursor_field": "created_at"
        }
    ]

    total_docs_ingested = 0

    for task in tasks_config:
        task_name = task["name"]
        cursor_field = task.get("cursor_field", "updated_at")
        
        # 1. Resolve Table Name
        table_name = get_table_name(reader, task["candidates"])
        if not table_name:
            logger.warning(f"Could not find table for {task_name} (tried {task['candidates']}). Skipping.")
            continue
            
        logger.info(f"Processing task: {task_name} (Table: {table_name})")
        
        # 2. Check Sync State
        last_updated = sync_manager.get_last_updated(table_name)
        if last_updated:
            logger.info(f"  - Last updated ({cursor_field}): {last_updated}")
        else:
            logger.info(f"  - Full sync")

        # 3. Fetch Records
        try:
            records = reader.fetch_records(table_name, last_updated=last_updated, updated_col=cursor_field)
        except Exception as e:
            logger.warning(f"  - Error fetching with {cursor_field} ({e}). trying full fetch...")
            # If cursor field is wrong/missing, this falls back.
            try:
                records = reader.execute_query(f"SELECT * FROM {table_name}")
            except Exception as e2:
                logger.error(f"  - Failed to fetch records: {e2}")
                continue

        if not records:
            logger.info("  - No new records found.")
            continue
            
        logger.info(f"  - Fetched {len(records)} records.")

        # 4. Serialize & Chunk
        documents = []
        max_updated_at = None
        
        for record in records:
            text = task["serializer"](record)
            
            # Metadata
            metadata = {
                "source": "mysql",
                "table": table_name,
                "task": task_name,
                "owner_id": None
            }
            if "id" in record:
                metadata["row_id"] = record["id"]
            
            # Map ownership
            if "user_id" in record:
                metadata["owner_id"] = record["user_id"]
            elif "actor_id" in record: # For audit logs
                metadata["owner_id"] = record["actor_id"]
            
            # Chunk
            docs = chunker.chunk(text, metadata)
            documents.extend(docs)
            
            # Track max cursor
            rec_updated = record.get(cursor_field)
            if rec_updated:
                rec_updated_str = str(rec_updated)
                
                # Update max if greater or if max is None
                # Note: string comparison of dates works for ISO format (YYYY-MM-DD...)
                if max_updated_at is None:
                    max_updated_at = rec_updated_str
                else:
                    if rec_updated_str > max_updated_at:
                        max_updated_at = rec_updated_str
        
        # 5. Embed & Persist
        if documents:
            embedder.add_documents(documents)
            total_docs_ingested += len(documents)
            logger.info(f"  - Embedded {len(documents)} documents.")
            
            # 6. Update Sync State
            if max_updated_at:
                sync_manager.update_state(table_name, max_updated_at)
                logger.info(f"  - Sync state updated to {max_updated_at}")
        else:
            logger.info("  - No valid documents generated.")

    logger.info(f"Ingestion complete. Total documents added: {total_docs_ingested}")
    return total_docs_ingested

if __name__ == "__main__":
    ingest()
