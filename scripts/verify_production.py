#!/usr/bin/env python3
"""
Production readiness verification script.
Tests all components for production deployment.
"""

import sys
import os
import logging
import requests

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from rag.ingestion import load_documents, split_documents
from rag.vector_store import build_or_load_vector_store
from rag.qa_chain import build_qa_chain
from config import load_config

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Check Python version, dependencies."""
    logger.info("Checking environment...")
    if sys.version_info < (3, 11):
        logger.error("Python 3.11+ required")
        return False

    try:
        import streamlit, langchain, langchain_mistralai, faiss
        logger.info("Dependencies OK")
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        return False

    # Check Mistral API key
    from config import load_config
    try:
        config = load_config()
        if not config.get("mistral_api_key"):
            logger.error("MISTRAL_API_KEY not set")
            return False
        logger.info("Mistral API key OK")
    except Exception as e:
        logger.error(f"Config check failed: {e}")
        return False

    return True

def check_ingestion():
    """Test document loading and chunking."""
    logger.info("Testing ingestion...")
    try:
        docs = load_documents("data/raw")
        chunks = split_documents(docs)
        if not chunks:
            logger.error("No chunks generated")
            return False
        logger.info(f"Ingestion OK: {len(docs)} docs -> {len(chunks)} chunks")
        return True
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        return False

def check_vector_store():
    """Test vector store creation/loading."""
    logger.info("Testing vector store...")
    try:
        from config import load_config
        config = load_config()
        docs = load_documents("data/raw")
        chunks = split_documents(docs)
        vector_store = build_or_load_vector_store(chunks, config)
        if vector_store.index.ntotal == 0:
            logger.error("Vector store empty")
            return False
        logger.info(f"Vector store OK: {vector_store.index.ntotal} vectors")
        return True
    except Exception as e:
        logger.error(f"Vector store failed: {e}")
        return False

def check_qa_chain():
    """Test QA chain functionality."""
    logger.info("Testing QA chain...")
    try:
        config = load_config()
        docs = load_documents("data/raw")
        chunks = split_documents(docs)
        vector_store = build_or_load_vector_store(chunks, config)
        qa_chain = build_qa_chain(vector_store, config)
        result = qa_chain("What is RAG?")
        if "answer" not in result or "source_documents" not in result:
            logger.error("QA chain returned invalid result")
            return False
        logger.info("QA chain OK")
        return True
    except Exception as e:
        logger.error(f"QA chain failed: {e}")
        return False

def main():
    logger.info("Starting production readiness verification...")

    checks = [
        ("Environment", check_environment),
        ("Ingestion", check_ingestion),
        ("Vector Store", check_vector_store),
        ("QA Chain", check_qa_chain),
    ]

    passed = 0
    total = len(checks)

    for name, check_func in checks:
        if check_func():
            logger.info(f"✅ {name}: PASS")
            passed += 1
        else:
            logger.error(f"❌ {name}: FAIL")

    logger.info(f"Verification complete: {passed}/{total} checks passed")

    if passed == total:
        logger.info("🎉 PROJECT IS PRODUCTION-READY")
        return True
    else:
        logger.error("❌ Project not ready for production")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)