import httpx
from typing import Dict, Any, Optional


class RAGClient:
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.client = httpx.Client(timeout=timeout)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.client.close()

    def health(self) -> Dict[str, Any]:
        """Check health endpoint."""
        try:
            response = self.client.get(f"{self.base_url}/internal/rag/health")
            return {
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": response.json() if response.status_code == 200 else None,
                "error": None
            }
        except Exception as e:
            return {
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e)
            }

    def ready(self) -> Dict[str, Any]:
        """Check readiness endpoint."""
        try:
            response = self.client.get(f"{self.base_url}/internal/rag/ready")
            return {
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": response.json() if response.status_code == 200 else None,
                "error": None
            }
        except Exception as e:
            return {
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e)
            }

    def ask(self, query: str, role: str, user_id: int, intent: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Send ask request to RAG service."""
        payload = {
            "query": query,
            "role": role,
            "user_id": user_id,
            "intent": intent,
            "context": context or {}
        }
        
        try:
            response = self.client.post(
                f"{self.base_url}/internal/rag/ask",
                json=payload
            )
            
            result = {
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": None,
                "error": None
            }
            
            if response.status_code == 200:
                result["response"] = response.json()
            else:
                try:
                    result["error"] = response.json()
                except:
                    result["error"] = response.text
            
            return result
            
        except httpx.TimeoutException:
            return {
                "status_code": 504,
                "success": False,
                "response": None,
                "error": "Request timeout"
            }
        except Exception as e:
            return {
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e)
            }

    def explain(self, query: str, role: str, user_id: int, intent: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Send explain request to RAG service for operations intents."""
        payload = {
            "query": query,
            "role": role,
            "user_id": user_id,
            "intent": intent,
            "context": context or {}
        }
        
        try:
            response = self.client.post(
                f"{self.base_url}/internal/rag/explain",
                json=payload
            )
            
            result = {
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": None,
                "error": None
            }
            
            if response.status_code == 200:
                result["response"] = response.json()
            else:
                try:
                    result["error"] = response.json()
                except:
                    result["error"] = response.text
            
            return result
            
        except httpx.TimeoutException:
            return {
                "status_code": 504,
                "success": False,
                "response": None,
                "error": "Request timeout"
            }
        except Exception as e:
            return {
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e)
            }

    def insights(self, query: str, role: str, user_id: int, intent: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Send insights request to RAG service for governance intents."""
        payload = {
            "query": query,
            "role": role,
            "user_id": user_id,
            "intent": intent,
            "context": context or {}
        }
        
        try:
            response = self.client.post(
                f"{self.base_url}/internal/rag/insights",
                json=payload
            )
            
            result = {
                "status_code": response.status_code,
                "success": response.status_code == 200,
                "response": None,
                "error": None
            }
            
            if response.status_code == 200:
                result["response"] = response.json()
            else:
                try:
                    result["error"] = response.json()
                except:
                    result["error"] = response.text
            
            return result
            
        except httpx.TimeoutException:
            return {
                "status_code": 504,
                "success": False,
                "response": None,
                "error": "Request timeout"
            }
        except Exception as e:
            return {
                "status_code": None,
                "success": False,
                "response": None,
                "error": str(e)
            }

    def close(self):
        """Close the HTTP client."""
        self.client.close()
