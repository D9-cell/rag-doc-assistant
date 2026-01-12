from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.rag.api import router as rag_router
from app.rag.config import settings
import time
import asyncio

app = FastAPI(
    title="Library RAG Service",
    description="Internal RAG service for library management system",
    version="1.0.0"
)

# Request size limit middleware
MAX_REQUEST_SIZE = 10 * 1024  # 10KB
REQUEST_TIMEOUT = 30  # seconds

@app.middleware("http")
async def limit_request_size(request: Request, call_next):
    if request.method in ["POST", "PUT", "PATCH"]:
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > MAX_REQUEST_SIZE:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request body too large"}
            )
    
    # Request timeout enforcement
    start_time = time.time()
    try:
        response = await asyncio.wait_for(call_next(request), timeout=REQUEST_TIMEOUT)
    except asyncio.TimeoutError:
        return JSONResponse(
            status_code=504,
            content={"detail": f"Request timeout after {REQUEST_TIMEOUT} seconds"}
        )
    
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# CORS middleware (restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Should be restricted to backend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register RAG router
app.include_router(rag_router)

@app.get("/")
async def root():
    return {
        "message": "Library RAG Service",
        "status": "running",
        "port": settings.RAG_PORT
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for service monitoring"""
    return {
        "status": "healthy",
        "service": "Library RAG Service",
        "timestamp": time.time()
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint for service monitoring"""
    return {
        "status": "ready",
        "service": "Library RAG Service",
        "timestamp": time.time()
    }

if __name__ == "__main__":
    import uvicorn
    print(f"Starting RAG service on {settings.RAG_HOST}:{settings.RAG_PORT}")
    uvicorn.run(
        app,
        host=settings.RAG_HOST,
        port=settings.RAG_PORT,
        timeout_keep_alive=30,
        limit_concurrency=100
    )