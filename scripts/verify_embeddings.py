#!/usr/bin/env python3
"""
Verification script for Phase 2: Embeddings and Vector Store.
This script tests the end-to-end ingestion, embedding, and vector store pipeline.
Run this script twice to verify persistence behavior.
"""

import sys
import os
import logging

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from rag.ingestion import load_documents, split_documents
from rag.vector_store import build_or_load_vector_store

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Phase 2 verification...")

    # Step 1: Load documents
    data_path = "data/raw"
    logger.info(f"Loading documents from {data_path}")
    try:
        docs = load_documents(data_path)
        logger.info(f"Loaded {len(docs)} documents")
    except Exception as e:
        logger.error(f"Failed to load documents: {e}")
        return

    # Step 2: Split documents
    logger.info("Splitting documents into chunks")
    try:
        chunks = split_documents(docs)
        logger.info(f"Split into {len(chunks)} chunks")
        if chunks:
            logger.info(f"Sample chunk metadata: {chunks[0].metadata}")
    except Exception as e:
        logger.error(f"Failed to split documents: {e}")
        return

    # Step 3: Build or load vector store
    logger.info("Building or loading vector store")
    try:
        vector_store = build_or_load_vector_store(chunks)
        logger.info("Vector store operation completed successfully")
        logger.info(f"Vector store has {vector_store.index.ntotal} vectors")
    except Exception as e:
        logger.error(f"Failed to build/load vector store: {e}")
        return

    logger.info("Phase 2 verification completed successfully")

if __name__ == "__main__":
    main()