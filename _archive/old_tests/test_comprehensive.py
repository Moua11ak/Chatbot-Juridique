#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
COMPREHENSIVE TEST SUITE for Professional RAG System
Tests 25+ diverse questions across multiple EU regulations
"""

import sys
import time

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from loguru import logger
from graph_rag import GraphRAGSystem

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    level="INFO"
)

# COMPREHENSIVE TEST QUESTIONS (25+ diverse questions)
TEST_QUESTIONS = [
    # ===== GDPR QUESTIONS (10 questions) =====
    {
        "category": "GDPR - Definitions",
        "question": "How is personal data defined in EU law?",
        "expected_keywords": ["personal", "data", "individual", "identified", "relating"],
        "expected_article": "Article 4"
    },
    {
        "category": "GDPR - Penalties",
        "question": "What are the GDPR penalties?",
        "expected_keywords": ["fine", "million", "euro", "penalty", "administrative"],
        "expected_article": "Article 83"
    },
    {
        "category": "GDPR - Penalties",
        "question": "What is the maximum fine under GDPR?",
        "expected_keywords": ["20", "million", "4%", "turnover", "whichever"],
        "expected_article": "Article 83"
    },
    {
        "category": "GDPR - Data Subject Rights",
        "question": "What rights do data subjects have under GDPR?",
        "expected_keywords": ["access", "erasure", "rectification", "portability", "object"],
        "expected_article": "Article 15"
    },
    {
        "category": "GDPR - Right to Access",
        "question": "What is the right of access under GDPR?",
        "expected_keywords": ["access", "confirmation", "copy", "personal data", "processing"],
        "expected_article": "Article 15"
    },
    {
        "category": "GDPR - Right to Erasure",
        "question": "When can I request erasure of my personal data?",
        "expected_keywords": ["erasure", "forgotten", "delete", "no longer necessary", "grounds"],
        "expected_article": "Article 17"
    },
    {
        "category": "GDPR - Consent",
        "question": "What are the conditions for valid consent under GDPR?",
        "expected_keywords": ["freely given", "specific", "informed", "unambiguous", "consent"],
        "expected_article": "Article 7"
    },
    {
        "category": "GDPR - Data Controller",
        "question": "Who is a data controller under GDPR?",
        "expected_keywords": ["controller", "determines", "purposes", "means", "processing"],
        "expected_article": "Article 4"
    },
    {
        "category": "GDPR - Data Breach",
        "question": "What is a personal data breach?",
        "expected_keywords": ["breach", "security", "accidental", "unlawful", "destruction"],
        "expected_article": "Article 4"
    },
    {
        "category": "GDPR - Lawful Processing",
        "question": "What are the lawful bases for processing personal data?",
        "expected_keywords": ["consent", "contract", "legal obligation", "legitimate interest", "vital"],
        "expected_article": "Article 6"
    },

    # ===== DIGITAL SERVICES ACT (DSA) QUESTIONS (5 questions) =====
    {
        "category": "DSA - Overview",
        "question": "What is the Digital Services Act?",
        "expected_keywords": ["digital", "services", "online", "platform", "regulation"],
        "expected_article": None
    },
    {
        "category": "DSA - Scope",
        "question": "What online platforms does the DSA apply to?",
        "expected_keywords": ["platform", "intermediary", "online", "digital", "services"],
        "expected_article": None
    },
    {
        "category": "DSA - Content Moderation",
        "question": "What are content moderation obligations under the DSA?",
        "expected_keywords": ["content", "moderation", "illegal", "removal", "notice"],
        "expected_article": None
    },
    {
        "category": "DSA - Very Large Platforms",
        "question": "What are very large online platforms under the DSA?",
        "expected_keywords": ["very large", "vlop", "platform", "million", "users"],
        "expected_article": None
    },
    {
        "category": "DSA - Obligations",
        "question": "What obligations do online platforms have under the DSA?",
        "expected_keywords": ["obligation", "platform", "transparency", "content", "users"],
        "expected_article": None
    },

    # ===== DIGITAL MARKETS ACT (DMA) QUESTIONS (5 questions) =====
    {
        "category": "DMA - Overview",
        "question": "What is the Digital Markets Act?",
        "expected_keywords": ["digital", "markets", "gatekeeper", "platform", "regulation"],
        "expected_article": None
    },
    {
        "category": "DMA - Gatekeepers",
        "question": "Who is a gatekeeper under the DMA?",
        "expected_keywords": ["gatekeeper", "platform", "core", "service", "designated"],
        "expected_article": None
    },
    {
        "category": "DMA - Core Platform Services",
        "question": "What are core platform services under the DMA?",
        "expected_keywords": ["core", "platform", "service", "search", "social"],
        "expected_article": None
    },
    {
        "category": "DMA - Obligations",
        "question": "What obligations do gatekeepers have under the DMA?",
        "expected_keywords": ["obligation", "gatekeeper", "interoperability", "data", "users"],
        "expected_article": None
    },
    {
        "category": "DMA - Prohibition",
        "question": "What practices are prohibited for gatekeepers?",
        "expected_keywords": ["prohibited", "gatekeeper", "combining", "preference", "data"],
        "expected_article": None
    },

    # ===== DATA PROTECTION & PRIVACY QUESTIONS (3 questions) =====
    {
        "category": "ePrivacy - Cookies",
        "question": "What are the rules for cookies under EU law?",
        "expected_keywords": ["cookie", "consent", "terminal", "equipment", "storage"],
        "expected_article": None
    },
    {
        "category": "Data Protection - Principles",
        "question": "What are the principles of data protection?",
        "expected_keywords": ["lawfulness", "fairness", "transparency", "purpose", "minimisation"],
        "expected_article": "Article 5"
    },
    {
        "category": "Free Flow - Data Localisation",
        "question": "Are data localisation requirements allowed in the EU?",
        "expected_keywords": ["localisation", "restriction", "free flow", "prohibited", "data"],
        "expected_article": None
    },

    # ===== CROSS-REGULATION QUESTIONS (2 questions) =====
    {
        "category": "Cross-Regulation",
        "question": "How do GDPR and DSA interact?",
        "expected_keywords": ["gdpr", "dsa", "personal", "data", "platform"],
        "expected_article": None
    },
    {
        "category": "Cross-Regulation",
        "question": "What is the difference between GDPR and ePrivacy Directive?",
        "expected_keywords": ["gdpr", "eprivacy", "personal", "data", "electronic"],
        "expected_article": None
    },
]

def test_query(rag_system, test_case, test_num, total):
    """Test a single query and evaluate results"""
    question = test_case["question"]
    category = test_case["category"]
    expected_keywords = test_case["expected_keywords"]
    expected_article = test_case.get("expected_article")

    print("\n" + "="*100)
    print(f"TEST {test_num}/{total}: {category}")
    print("="*100)
    print(f"❓ QUESTION: {question}")

    start_time = time.time()

    try:
        response = rag_system.answer_question(question)
        elapsed = time.time() - start_time

        print(f"\n⏱️  Response Time: {elapsed:.2f}s")
        print(f"📊 Confidence: {response['confidence']:.0%}")
        print(f"\n💡 ANSWER:")
        print("-" * 100)
        answer_display = response['answer'][:300] + "..." if len(response['answer']) > 300 else response['answer']
        print(answer_display)
        print("-" * 100)

        # Source analysis
        if response.get('sources'):
            top_source = response['sources'][0]
            print(f"\n📚 TOP SOURCE: {top_source['celex']} - {top_source['title'][:60]}...")
            print(f"   Relevance: {top_source['relevance_score']:.1%}")

        # Keyword matching
        answer_lower = response['answer'].lower()
        found_keywords = [kw for kw in expected_keywords if kw in answer_lower]
        keyword_match_rate = len(found_keywords) / len(expected_keywords)

        # Article check
        article_found = False
        if expected_article:
            article_found = expected_article.lower() in answer_lower

        # Evaluation
        print(f"\n✅ EVALUATION:")
        print(f"   Speed: {'⚡ FAST' if elapsed < 10 else '⏳ ACCEPTABLE' if elapsed < 30 else '❌ SLOW'} ({elapsed:.1f}s)")
        print(f"   Confidence: {'✅ HIGH' if response['confidence'] > 0.75 else '⚠️  MEDIUM' if response['confidence'] > 0.50 else '❌ LOW'} ({response['confidence']:.0%})")
        print(f"   Keywords: {'✅ GOOD' if keyword_match_rate >= 0.4 else '⚠️  PARTIAL' if keyword_match_rate > 0 else '❌ NONE'} ({len(found_keywords)}/{len(expected_keywords)} found)")
        if expected_article:
            print(f"   Article: {'✅ FOUND' if article_found else '❌ MISSING'} ({expected_article})")

        return {
            'success': True,
            'time': elapsed,
            'confidence': response['confidence'],
            'keyword_match_rate': keyword_match_rate,
            'article_found': article_found,
            'category': category
        }

    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n❌ ERROR after {elapsed:.2f}s: {str(e)[:100]}")
        logger.exception("Query failed")
        return {
            'success': False,
            'time': elapsed,
            'error': str(e),
            'category': category
        }

def main():
    """Run comprehensive test suite"""
    print("\n" + "="*100)
    print("🚀 PROFESSIONAL RAG SYSTEM - COMPREHENSIVE TEST SUITE (25+ QUESTIONS)")
    print("="*100)

    # Initialize
    print("\n📦 Initializing Professional RAG System...")
    rag_system = GraphRAGSystem()

    if rag_system.index is None:
        print("📊 Loading FAISS index...")
        rag_system.load_faiss_index()

    print(f"✅ System ready! {len(rag_system.documents)} documents loaded")

    # Run tests
    results = []
    total_tests = len(TEST_QUESTIONS)

    for i, test_case in enumerate(TEST_QUESTIONS, 1):
        result = test_query(rag_system, test_case, i, total_tests)
        results.append(result)
        time.sleep(1)  # Brief pause

    # COMPREHENSIVE SUMMARY
    print("\n\n" + "="*100)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("="*100)

    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]

    if successful:
        avg_time = sum(r['time'] for r in successful) / len(successful)
        avg_confidence = sum(r['confidence'] for r in successful) / len(successful)
        avg_keyword_match = sum(r['keyword_match_rate'] for r in successful) / len(successful)

        print(f"\n✅ Successful Queries: {len(successful)}/{total_tests} ({len(successful)/total_tests*100:.1f}%)")
        print(f"⏱️  Average Response Time: {avg_time:.2f}s")
        print(f"📊 Average Confidence: {avg_confidence:.0%}")
        print(f"🎯 Average Keyword Match: {avg_keyword_match:.0%}")

        # Category breakdown
        print(f"\n📁 PERFORMANCE BY CATEGORY:")
        categories = {}
        for r in successful:
            cat = r['category'].split(' - ')[0]  # Extract main category
            if cat not in categories:
                categories[cat] = {'count': 0, 'total_conf': 0, 'total_keyword': 0}
            categories[cat]['count'] += 1
            categories[cat]['total_conf'] += r['confidence']
            categories[cat]['total_keyword'] += r['keyword_match_rate']

        for cat, stats in sorted(categories.items()):
            avg_cat_conf = stats['total_conf'] / stats['count']
            avg_cat_keyword = stats['total_keyword'] / stats['count']
            print(f"   {cat}: {stats['count']} tests | Conf: {avg_cat_conf:.0%} | Keywords: {avg_cat_keyword:.0%}")

        print(f"\n🎯 OVERALL PERFORMANCE RATING:")
        speed_rating = "⚡ EXCELLENT" if avg_time < 10 else "✅ GOOD" if avg_time < 20 else "⚠️  ACCEPTABLE"
        quality_rating = "⚡ EXCELLENT" if avg_confidence > 0.80 else "✅ GOOD" if avg_confidence > 0.65 else "⚠️  ACCEPTABLE"
        accuracy_rating = "⚡ EXCELLENT" if avg_keyword_match > 0.50 else "✅ GOOD" if avg_keyword_match > 0.30 else "⚠️  NEEDS IMPROVEMENT"

        print(f"   Speed: {speed_rating} ({avg_time:.1f}s avg)")
        print(f"   Quality: {quality_rating} ({avg_confidence:.0%} avg confidence)")
        print(f"   Accuracy: {accuracy_rating} ({avg_keyword_match:.0%} keyword match)")

    if failed:
        print(f"\n❌ Failed Queries: {len(failed)}")
        for i, r in enumerate(failed, 1):
            print(f"   {i}. {r['category']}: {r.get('error', 'Unknown')[:60]}")

    print("\n" + "="*100)
    print("✅ COMPREHENSIVE TEST COMPLETE")
    print("="*100 + "\n")

if __name__ == "__main__":
    main()
