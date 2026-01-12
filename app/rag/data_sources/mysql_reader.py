from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from app.rag.config import settings
import logging

logger = logging.getLogger(__name__)

class MySQLReader:
    _engine: Engine = None

    @classmethod
    def get_engine(cls):
        if cls._engine is None:
            # Construct connection string
            # mysql+pymysql://user:password@host:port/dbname
            connection_string = (
                f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}"
                f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
            )
            cls._engine = create_engine(
                connection_string,
                pool_size=5,
                max_overflow=10,
                pool_recycle=3600,
                pool_pre_ping=True, # Handles dropped connections
                echo=False
            )
        return cls._engine

    def execute_query(self, query: str, params: dict = None):
        """
        Executes a safe read-only query. 
        Note: True read-only enforcement in SQL is complex without DB user restrictions,
        but we avoid calling commit() and use this for SELECTs.
        """
        engine = self.get_engine()
        with engine.connect() as connection:
            try:
                result = connection.execute(text(query), params or {})
                # Fetch keys and values to return dicts
                keys = result.keys()
                return [dict(zip(keys, row)) for row in result.fetchall()]
            except Exception as e:
                logger.error(f"Database query failed: {e}")
                raise

    def get_last_updated(self, table_name: str, updated_col: str = "updated_at"):
        """
        Helper to find the max updated_at for sync checks.
        """
        query = f"SELECT MAX({updated_col}) as last_val FROM {table_name}"
        try:
            res = self.execute_query(query)
            return res[0]['last_val'] if res and res[0]['last_val'] else None
        except Exception:
             # Fallback if column doesn't exist
            return None

    def fetch_records(self, table_name: str, last_updated=None, updated_col="updated_at", limit=None):
        query = f"SELECT * FROM {table_name}"
        params = {}
        if last_updated:
            query += f" WHERE {updated_col} > :last_updated"
            params["last_updated"] = last_updated
        
        # Order by updated_at to ensuring we verify sync logic correctly
        # But if table lacks updated_at, might fail.
        # We'll assume standard tables have it or we fetch all.
        
        if limit:
            query += f" LIMIT {limit}"
            
        return self.execute_query(query, params)
