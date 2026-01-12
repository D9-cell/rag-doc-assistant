import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from typing import Dict, Any, List, Optional


class DBClient:
    def __init__(self):
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = os.getenv("DB_PORT", "3306")
        db_user = os.getenv("DB_USER", "deepon")
        db_password = os.getenv("DB_PASSWORD", "Pass123")
        db_name = os.getenv("DB_NAME", "library_db")
        
        connection_string = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        self.engine = create_engine(connection_string, pool_pre_ping=True, pool_recycle=3600)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def execute_query(self, query: str, params: Dict = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results as list of dicts."""
        with self.SessionLocal() as session:
            result = session.execute(text(query), params or {})
            columns = result.keys()
            return [dict(zip(columns, row)) for row in result.fetchall()]
    
    def fetch_random_student(self) -> Optional[Dict[str, Any]]:
        """Fetch a random student user."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'STUDENT' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query)
        return results[0] if results else None
    
    def fetch_random_teacher(self) -> Optional[Dict[str, Any]]:
        """Fetch a random teacher user."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'TEACHER' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query)
        return results[0] if results else None
    
    def fetch_random_library_worker(self) -> Optional[Dict[str, Any]]:
        """Fetch a random library worker (STAFF role)."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'STAFF' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query)
        return results[0] if results else None
    
    def fetch_random_admin(self) -> Optional[Dict[str, Any]]:
        """Fetch a random admin user."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'ADMIN' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query)
        return results[0] if results else None
    
    def fetch_fine_for_user(self, user_id: int) -> List[Dict[str, Any]]:
        """Fetch all fines for a specific user."""
        query = """
        SELECT f.id, f.amount, f.reason, f.status, f.created_at,
               b.issued_at as borrow_date, b.due_date, b.returned_at,
               bk.title as book_title
        FROM fines f
        JOIN borrow_transactions b ON f.borrow_transaction_id = b.id
        JOIN book_copies bc ON b.book_copy_id = bc.id
        JOIN books bk ON bc.book_id = bk.id
        WHERE f.user_id = :user_id
        ORDER BY f.created_at DESC
        """
        return self.execute_query(query, {"user_id": user_id})
    
    def fetch_active_borrow_for_user(self, user_id: int) -> List[Dict[str, Any]]:
        """Fetch active (unreturned) borrow transactions for a user."""
        query = """
        SELECT b.id, b.issued_at, b.due_date, b.returned_at,
               bk.title as book_title, bc.id as copy_id
        FROM borrow_transactions b
        JOIN book_copies bc ON b.book_copy_id = bc.id
        JOIN books bk ON bc.book_id = bk.id
        WHERE b.user_id = :user_id AND b.returned_at IS NULL
        ORDER BY b.due_date ASC
        """
        return self.execute_query(query, {"user_id": user_id})
    
    def fetch_overdue_borrow(self) -> Optional[Dict[str, Any]]:
        """Fetch a random overdue borrow."""
        query = """
        SELECT b.id, b.user_id, b.issued_at, b.due_date,
               bk.title as book_title, u.username, u.full_name
        FROM borrow_transactions b
        JOIN book_copies bc ON b.book_copy_id = bc.id
        JOIN books bk ON bc.book_id = bk.id
        JOIN users u ON b.user_id = u.id
        WHERE b.returned_at IS NULL AND b.due_date < CURDATE()
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query)
        return results[0] if results else None
    
    def fetch_unpaid_fines(self) -> List[Dict[str, Any]]:
        """Fetch all unpaid fines."""
        query = """
        SELECT f.id, f.amount, f.reason, f.status, f.created_at,
               u.username, u.full_name
        FROM fines f
        JOIN users u ON f.user_id = u.id
        WHERE f.status = 'UNPAID'
        ORDER BY f.created_at DESC
        """
        return self.execute_query(query)
    
    def fetch_total_fines_amount(self) -> float:
        """Get total amount of all fines."""
        query = """
        SELECT SUM(amount) as total
        FROM fines
        WHERE status = 'UNPAID'
        """
        results = self.execute_query(query)
        return float(results[0]["total"]) if results and results[0]["total"] else 0.0
    
    def fetch_policy_violations(self) -> List[Dict[str, Any]]:
        """Fetch policy violations from audit logs."""
        query = """
        SELECT al.id, al.action, al.details, al.created_at,
               u.username, u.full_name
        FROM audit_logs al
        JOIN users u ON al.user_id = u.id
        WHERE al.action LIKE '%violation%' OR al.action LIKE '%policy%'
        ORDER BY al.created_at DESC
        LIMIT 10
        """
        return self.execute_query(query)
    
    def fetch_audit_logs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent audit logs."""
        query = """
        SELECT al.id, al.action, al.details, al.created_at,
               u.username, u.full_name
        FROM audit_logs al
        JOIN users u ON al.user_id = u.id
        ORDER BY al.created_at DESC
        LIMIT :limit
        """
        return self.execute_query(query, {"limit": limit})
    
    def fetch_all_students(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch multiple student users."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'STUDENT' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        ORDER BY RAND()
        LIMIT :limit
        """
        return self.execute_query(query, {"limit": limit})
    
    def fetch_different_teacher(self, exclude_user_id: int) -> Optional[Dict[str, Any]]:
        """Fetch a random teacher different from the given user."""
        query = """
        SELECT u.id as user_id, u.username, u.email, u.full_name, r.name as role
        FROM users u
        JOIN user_roles ur ON u.id = ur.user_id
        JOIN roles r ON ur.role_id = r.id
        WHERE r.name = 'TEACHER' AND u.status = 'ACTIVE' AND u.is_deleted = 0
        AND u.id != :exclude_user_id
        ORDER BY RAND()
        LIMIT 1
        """
        results = self.execute_query(query, {"exclude_user_id": exclude_user_id})
        return results[0] if results else None
    
    def close(self):
        """Close the database connection."""
        self.engine.dispose()


_db_client_instance = None


def get_db_client() -> DBClient:
    """Get singleton database client."""
    global _db_client_instance
    if _db_client_instance is None:
        _db_client_instance = DBClient()
    return _db_client_instance
