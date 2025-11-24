"""
Complete System Test - Runs full pipeline and tests QA
This script tests all improvements made to the system
"""

import sys
import os
from pathlib import Path
from loguru import logger

# Configure logging
logger.remove()
logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")

def main():
    logger.info("="*70)
    logger.info("COMPLETE SYSTEM TEST - Legal Document Graph-RAG")
    logger.info("="*70)

    # Step 1: Fetch documents
    logger.info("\n[STEP 1/5] Fetching EUR-Lex Documents...")
    from eurlex_fetcher import EURLexFetcher
    fetcher = EURLexFetcher()
    count = fetcher.fetch_all(limit=5)
    logger.success(f"✅ Fetched {count} documents")

    if count == 0:
        logger.error("❌ Failed to fetch documents!")
        sys.exit(1)

    # Step 2: Process with NLP
    logger.info("\n[STEP 2/5] Processing Documents with NLP...")
    from nlp_processor import LegalNLPProcessor
    processor = LegalNLPProcessor()
    count = processor.process_all()
    logger.success(f"✅ Processed {count} documents")

    if count == 0:
        logger.error("❌ Failed to process documents!")
        sys.exit(1)

    # Step 3: Build Knowledge Graph
    logger.info("\n[STEP 3/5] Building Knowledge Graph...")
    from graph_builder import LegalKnowledgeGraph
    graph = LegalKnowledgeGraph()
    graph.build_complete_graph()
    logger.success("✅ Knowledge graph built")

    # Step 4: Build RAG Index
    logger.info("\n[STEP 4/5] Building RAG Index...")
    from graph_rag import GraphRAGSystem
    rag = GraphRAGSystem()
    rag.build_faiss_index()
    logger.success("✅ RAG index built")

    # Step 5: Test QA System
    logger.info("\n[STEP 5/5] Testing QA System...")
    test_queries = [
        "How is personal data defined in EU law?",
        "What are the GDPR penalties?",
        "What rights do data subjects have?",
    ]

    for i, query in enumerate(test_queries, 1):
        logger.info(f"\n[Query {i}/{len(test_queries)}] {query}")
        response = rag.answer_question(query)

        logger.info(f"  Answer (Confidence: {response['confidence']:.0%}):")
        logger.info(f"  {response['answer'][:200]}...")
        logger.info(f"  Sources: {len(response['sources'])} documents")

        if response['confidence'] < 0.3:
            logger.warning(f"  ⚠️  Low confidence answer")
        else:
            logger.success(f"  ✅ Good answer")

    logger.info("\n" + "="*70)
    logger.success("✅ COMPLETE SYSTEM TEST PASSED!")
    logger.info("="*70)
    logger.info("\nSystem is ready to use. Run: python main.py --step chatbot")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.warning("\n\n⚠️  Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
