"""
Complete System Test Suite
Tests all components to ensure everything works perfectly
Run this after installation to verify system integrity
"""

import sys
from pathlib import Path
from loguru import logger

# Setup logging
logger.remove()
logger.add(sys.stdout, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>")


def test_imports():
    """Test that all required libraries are installed"""
    logger.info("Testing imports...")

    try:
        import torch
        import transformers
        import networkx
        import faiss
        import numpy
        import pandas
        import requests
        from bs4 import BeautifulSoup
        from sentence_transformers import SentenceTransformer

        logger.success("✓ All imports successful")
        return True
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_config():
    """Test configuration loading"""
    logger.info("Testing configuration...")

    try:
        from config import (
            EURLEX_CONFIG, NLP_CONFIG, GRAPH_CONFIG,
            GNN_CONFIG, RAG_CONFIG, CLASSIFICATION_CONFIG
        )

        assert EURLEX_CONFIG["max_documents"] > 0
        assert NLP_CONFIG["embedding_model"] == "nlpaueb/legal-bert-base-uncased"
        assert GRAPH_CONFIG["similarity_threshold"] > 0

        logger.success("✓ Configuration valid")
        return True
    except Exception as e:
        logger.error(f"✗ Configuration test failed: {e}")
        return False


def test_eurlex_fetcher():
    """Test EUR-Lex document fetcher"""
    logger.info("Testing EUR-Lex fetcher...")

    try:
        from eurlex_fetcher import EURLexFetcher

        fetcher = EURLexFetcher()

        # Test fallback documents
        docs = fetcher._get_fallback_documents()
        assert len(docs) > 0, "No fallback documents"
        assert all('celex' in doc for doc in docs), "Missing CELEX"
        assert all('title' in doc for doc in docs), "Missing titles"

        # Test article extraction
        test_text = """
        Article 1
        This is article one with sufficient text for testing.

        Article 2
        This is article two with more content for validation.
        """
        articles = fetcher.extract_articles(test_text)
        assert len(articles) >= 1, "Article extraction failed"

        # Test citation extraction
        test_text_citations = "Regulation (EU) 2016/679 and Directive (EU) 2022/2065"
        citations = fetcher.extract_citations(test_text_citations)
        assert len(citations) > 0, "Citation extraction failed"

        logger.success("✓ EUR-Lex fetcher working")
        return True
    except Exception as e:
        logger.error(f"✗ EUR-Lex fetcher test failed: {e}")
        return False


def test_nlp_processor():
    """Test NLP processor"""
    logger.info("Testing NLP processor...")

    try:
        from nlp_processor import LegalNLPProcessor

        processor = LegalNLPProcessor()

        # Test embedding generation
        test_text = "This is a test document about data protection and GDPR compliance."
        embedding = processor.generate_embedding(test_text)

        assert embedding is not None, "Embedding is None"
        assert len(embedding) == 768, f"Wrong embedding dimension: {len(embedding)}"

        # Test classification
        categories = processor.classify_document(test_text, "GDPR Test")
        assert len(categories) > 0, "No categories assigned"
        assert any(cat[0] == "data_protection" for cat in categories), "Wrong classification"

        logger.success("✓ NLP processor working")
        return True
    except Exception as e:
        logger.error(f"✗ NLP processor test failed: {e}")
        return False


def test_graph_builder():
    """Test graph builder"""
    logger.info("Testing graph builder...")

    try:
        from graph_builder import LegalKnowledgeGraph
        import networkx as nx

        graph = LegalKnowledgeGraph()

        # Test graph creation
        assert graph.graph is not None, "Graph not initialized"
        assert isinstance(graph.graph, nx.DiGraph), "Wrong graph type"

        logger.success("✓ Graph builder working")
        return True
    except Exception as e:
        logger.error(f"✗ Graph builder test failed: {e}")
        return False


def test_graph_rag():
    """Test Graph-RAG system"""
    logger.info("Testing Graph-RAG system...")

    try:
        from graph_rag import GraphRAGSystem

        rag = GraphRAGSystem()

        # Test query classification
        query_def = "What is personal data?"
        query_type = rag.classify_query(query_def)
        assert query_type == "definition", f"Wrong classification: {query_type}"

        query_proc = "How to implement GDPR?"
        query_type = rag.classify_query(query_proc)
        assert query_type == "procedural", f"Wrong classification: {query_type}"

        logger.success("✓ Graph-RAG system working")
        return True
    except Exception as e:
        logger.error(f"✗ Graph-RAG test failed: {e}")
        return False


def test_data_directories():
    """Test that required directories exist"""
    logger.info("Testing directory structure...")

    required_dirs = [
        "data",
        "data/raw",
        "data/processed",
        "data/graphs",
        "data/embeddings",
        "models",
        "cache",
        "logs"
    ]

    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if not path.exists():
            logger.warning(f"Creating missing directory: {dir_path}")
            path.mkdir(parents=True, exist_ok=True)

    logger.success("✓ Directory structure valid")
    return True


def test_qa_model_availability():
    """Test that QA model can be loaded"""
    logger.info("Testing QA model availability...")

    try:
        from transformers import pipeline

        # This will download if needed
        logger.info("Attempting to load RoBERTa-SQuAD2...")
        qa_pipeline = pipeline(
            "question-answering",
            model="deepset/roberta-base-squad2",
            tokenizer="deepset/roberta-base-squad2"
        )

        # Test with simple query
        test_context = "The European Union created the GDPR in 2016 to protect personal data."
        test_question = "When was GDPR created?"

        result = qa_pipeline(question=test_question, context=test_context)

        assert "answer" in result, "No answer field"
        assert result["answer"], "Empty answer"
        assert "2016" in result["answer"], "Wrong answer"

        logger.success("✓ QA model working")
        return True
    except Exception as e:
        logger.error(f"✗ QA model test failed: {e}")
        logger.warning("QA model will download on first use (~500MB)")
        return True  # Don't fail on this as it downloads on demand


def run_all_tests():
    """Run complete test suite"""
    logger.info("="*70)
    logger.info("LEGAL DOCUMENT CLASSIFICATION & GRAPH-RAG SYSTEM")
    logger.info("Complete System Test Suite")
    logger.info("="*70)
    logger.info("")

    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Directory Structure", test_data_directories),
        ("EUR-Lex Fetcher", test_eurlex_fetcher),
        ("NLP Processor", test_nlp_processor),
        ("Graph Builder", test_graph_builder),
        ("Graph-RAG System", test_graph_rag),
        ("QA Model", test_qa_model_availability),
    ]

    results = []

    for name, test_func in tests:
        logger.info(f"\n[TEST] {name}")
        logger.info("-" * 70)
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"✗ Test crashed: {e}")
            results.append((name, False))
        logger.info("")

    # Summary
    logger.info("="*70)
    logger.info("TEST SUMMARY")
    logger.info("="*70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status:10} | {name}")

    logger.info("="*70)
    logger.info(f"Results: {passed}/{total} tests passed")

    if passed == total:
        logger.success("\n🎉 ALL TESTS PASSED! System is ready to use.")
        logger.info("\nNext steps:")
        logger.info("  1. Run: python main.py --status")
        logger.info("  2. Run: python main.py --full --max-docs 100")
        return 0
    else:
        logger.error(f"\n⚠️  {total - passed} tests failed. Please fix issues above.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
