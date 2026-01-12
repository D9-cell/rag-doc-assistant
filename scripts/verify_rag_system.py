#!/usr/bin/env python3
"""
Full system verification script for RAG system (Phases 1-3).
Tests end-to-end ingestion, embeddings, vector store, retrieval, and prompting.
"""

import sys
import os
import logging

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from rag.ingestion import load_documents, split_documents
from rag.vector_store import build_or_load_vector_store
from rag.qa_chain import build_qa_chain
from config import load_config

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting full RAG system verification...")

    # Phase 1: Ingestion
    data_path = "data/raw"
    logger.info("Phase 1: Loading and splitting documents")
    docs = load_documents(data_path)
    chunks = split_documents(docs)
    logger.info(f"Loaded {len(docs)} documents, split into {len(chunks)} chunks")

    # Phase 2: Vector Store
    logger.info("Phase 2: Building or loading vector store")
    config = load_config()
    vector_store = build_or_load_vector_store(chunks, config)
    logger.info(f"Vector store ready with {vector_store.index.ntotal} vectors")

    # Phase 3: QA Chain
    logger.info("Phase 3: Building QA chain")
    qa_chain = build_qa_chain(vector_store, config)
    logger.info("QA chain ready")

    # Behavioral Tests
    logger.info("Running behavioral tests...")

    # Test 1: In-scope question
    question1 = "What is Retrieval-Augmented Generation?"
    logger.info(f"Test 1 - In-scope question: {question1}")
    result1 = qa_chain(question1)
    sources1 = [doc.metadata['source'] for doc in result1['source_documents']]
    logger.info(f"Retrieved {len(result1['source_documents'])} chunks")
    logger.info(f"Answer: {result1['answer'][:200]}...")
    logger.info(f"Sources: {set(sources1)}")
    # Check if answer mentions RAG or similar
    if "retrieval" in result1['answer'].lower() or "augmented" in result1['answer'].lower():
        logger.info("✓ Grounding respected: Answer appears based on context")
    else:
        logger.warning("⚠ Grounding check: Answer may not be grounded")

    # Test 2: Out-of-scope question
    question2 = "What is the capital of France?"
    logger.info(f"Test 2 - Out-of-scope question: {question2}")
    result2 = qa_chain(question2)
    sources2 = [doc.metadata['source'] for doc in result2['source_documents']]
    logger.info(f"Retrieved {len(result2['source_documents'])} chunks")
    logger.info(f"Answer: {result2['answer']}")
    logger.info(f"Sources: {set(sources2)}")
    # Check if it says don't know
    if "don't know" in result2['answer'].lower() or "not in the context" in result2['answer'].lower():
        logger.info("✓ Grounding respected: Correctly refused out-of-scope question")
    else:
        logger.warning("⚠ Grounding check: Did not refuse out-of-scope question")

    logger.info("Full RAG system verification completed")

if __name__ == "__main__":
    main()