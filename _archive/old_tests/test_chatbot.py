#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to evaluate chatbot performance
Tests multiple queries and measures speed, accuracy, and quality
"""

import sys
import time
import os

# Fix Windows encoding issues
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

def test_query(rag_system, query, expected_keywords=None):
    """Test a single query and evaluate results"""
    print("\n" + "="*80)
    print(f"🔍 QUERY: {query}")
    print("="*80)

    start_time = time.time()

    try:
        response = rag_system.answer_question(query)
        elapsed = time.time() - start_time

        print(f"\n⏱️  Response Time: {elapsed:.2f} seconds")
        print(f"📊 Confidence: {response['confidence']:.0%}")
        print(f"\n📝 ANSWER:")
        print("-" * 80)
        print(response['answer'])
        print("-" * 80)

        # Sources
        if response.get('sources'):
            print(f"\n📚 SOURCES ({len(response['sources'])} documents):")
            for i, source in enumerate(response['sources'][:5], 1):
                print(f"  {i}. {source['title'][:70]}")
                print(f"     CELEX: {source['celex']} | Relevance: {source['relevance_score']:.1%}")
                if source.get('text'):
                    print(f"     Size: {len(source['text'])} chars")

        # Evaluation
        print(f"\n✅ EVALUATION:")
        print(f"   Speed: {'⚡ FAST' if elapsed < 5 else '⚠️ SLOW' if elapsed < 30 else '❌ TOO SLOW'} ({elapsed:.1f}s)")
        print(f"   Quality: {'✅ HIGH' if response['confidence'] > 0.7 else '⚠️ MEDIUM' if response['confidence'] > 0.4 else '❌ LOW'} ({response['confidence']:.0%})")
        print(f"   Sources: {'✅ GOOD' if len(response.get('sources', [])) >= 3 else '⚠️ LIMITED'} ({len(response.get('sources', []))} docs)")

        # Keyword check
        if expected_keywords:
            answer_lower = response['answer'].lower()
            found_keywords = [kw for kw in expected_keywords if kw.lower() in answer_lower]
            print(f"   Keywords: {len(found_keywords)}/{len(expected_keywords)} found {found_keywords}")

        return {
            'success': True,
            'time': elapsed,
            'confidence': response['confidence'],
            'num_sources': len(response.get('sources', [])),
            'answer_length': len(response['answer'])
        }

    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n❌ ERROR after {elapsed:.2f}s: {e}")
        logger.exception("Query failed")
        return {
            'success': False,
            'time': elapsed,
            'error': str(e)
        }

def main():
    """Run comprehensive chatbot tests"""
    print("\n" + "="*80)
    print("🚀 LEGAL AI CHATBOT - COMPREHENSIVE PERFORMANCE TEST")
    print("="*80)

    # Initialize
    print("\n📦 Initializing Graph-RAG System...")
    rag_system = GraphRAGSystem()

    if rag_system.index is None:
        print("📊 Loading FAISS index...")
        rag_system.load_faiss_index()

    print(f"✅ System ready! {len(rag_system.documents)} documents loaded")

    # Test queries with expected keywords
    test_cases = [
        {
            'query': "How is personal data defined in EU law?",
            'keywords': ['personal', 'data', 'individual', 'identified', 'relating']
        },
        {
            'query': "What are the GDPR penalties?",
            'keywords': ['penalty', 'fine', 'million', 'euro', 'turnover']
        },
        {
            'query': "What rights do data subjects have?",
            'keywords': ['right', 'access', 'erasure', 'rectification', 'subject']
        },
        {
            'query': "What is the Digital Services Act?",
            'keywords': ['digital', 'services', 'platform', 'online']
        }
    ]

    # Run tests
    results = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n\n{'#'*80}")
        print(f"TEST {i}/{len(test_cases)}")
        print(f"{'#'*80}")

        result = test_query(
            rag_system,
            test_case['query'],
            test_case.get('keywords')
        )
        results.append(result)

        time.sleep(1)  # Brief pause between tests

    # Summary
    print("\n\n" + "="*80)
    print("📊 FINAL PERFORMANCE SUMMARY")
    print("="*80)

    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]

    if successful:
        avg_time = sum(r['time'] for r in successful) / len(successful)
        avg_confidence = sum(r['confidence'] for r in successful) / len(successful)
        avg_sources = sum(r['num_sources'] for r in successful) / len(successful)

        print(f"\n✅ Successful Queries: {len(successful)}/{len(results)}")
        print(f"⏱️  Average Response Time: {avg_time:.2f} seconds")
        print(f"📊 Average Confidence: {avg_confidence:.0%}")
        print(f"📚 Average Sources per Query: {avg_sources:.1f}")

        print(f"\n🎯 PERFORMANCE RATING:")
        speed_rating = "⚡ EXCELLENT" if avg_time < 5 else "✅ GOOD" if avg_time < 15 else "⚠️ ACCEPTABLE" if avg_time < 30 else "❌ POOR"
        quality_rating = "⚡ EXCELLENT" if avg_confidence > 0.75 else "✅ GOOD" if avg_confidence > 0.6 else "⚠️ ACCEPTABLE" if avg_confidence > 0.45 else "❌ POOR"

        print(f"   Speed: {speed_rating} ({avg_time:.1f}s avg)")
        print(f"   Quality: {quality_rating} ({avg_confidence:.0%} avg)")
        print(f"   Sources: {'✅ GOOD' if avg_sources >= 3 else '⚠️ LIMITED'} ({avg_sources:.1f} avg)")

    if failed:
        print(f"\n❌ Failed Queries: {len(failed)}")
        for i, r in enumerate(failed, 1):
            print(f"   {i}. Error: {r.get('error', 'Unknown')}")

    print("\n" + "="*80)
    print("✅ TEST COMPLETE")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
