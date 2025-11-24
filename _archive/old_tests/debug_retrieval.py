#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Debug document retrieval to find why GDPR isn't being retrieved"""

import sys
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from graph_rag import GraphRAGSystem
import numpy as np

# Initialize
rag = GraphRAGSystem()
rag.load_faiss_index()

# Test queries
test_queries = [
    "How is personal data defined in EU law?",
    "What are the GDPR penalties?",
    "What rights do data subjects have under GDPR?"
]

print("\n" + "="*80)
print("DOCUMENT RETRIEVAL DEBUG")
print("="*80)

for query in test_queries:
    print(f"\n🔍 QUERY: {query}")
    print("-" * 80)

    # TEST 1: Raw FAISS scores (without re-ranking)
    print("\n📊 RAW FAISS SCORES (NO RE-RANKING):")
    query_embedding = rag.nlp_processor.generate_embedding(query)
    query_embedding = query_embedding.reshape(1, -1).astype("float32")
    import faiss
    faiss.normalize_L2(query_embedding)
    scores, indices = rag.index.search(query_embedding, 10)

    gdpr_raw_rank = None
    for i, (score, idx) in enumerate(zip(scores[0], indices[0]), 1):
        doc = rag.documents[idx]
        is_gdpr = "⭐ GDPR" if "32016R0679" in doc["celex"] else ""
        print(f"  #{i:2d} {score:.4f} - {doc['celex']}: {doc['title'][:50]}... {is_gdpr}")
        if "32016R0679" in doc["celex"]:
            gdpr_raw_rank = i

    # TEST 2: With intelligent re-ranking
    print("\n✨ WITH INTELLIGENT RE-RANKING:")
    retrieved_docs = rag.retrieve_similar_documents(query)

    gdpr_reranked = None
    for i, doc in enumerate(retrieved_docs, 1):
        is_gdpr = "⭐ GDPR" if "32016R0679" in doc["celex"] else ""
        boost_info = f" (+{doc.get('boost_applied', 0):.2f})" if doc.get('boost_applied', 0) > 0 else ""
        print(f"  #{i:2d} {doc['retrieval_score']:.4f}{boost_info} - {doc['celex']}: {doc['title'][:50]}... {is_gdpr}")
        if "32016R0679" in doc["celex"]:
            gdpr_reranked = i

    # Summary
    print(f"\n📈 GDPR RANKING COMPARISON:")
    print(f"   Before re-ranking: #{gdpr_raw_rank if gdpr_raw_rank else 'NOT IN TOP 10'}")
    print(f"   After re-ranking:  #{gdpr_reranked if gdpr_reranked else 'NOT IN TOP 5'}")
    if gdpr_raw_rank and gdpr_reranked and gdpr_reranked < gdpr_raw_rank:
        improvement = gdpr_raw_rank - gdpr_reranked
        print(f"   ✅ IMPROVEMENT: Moved up {improvement} position{'s' if improvement > 1 else ''}!")

print("\n" + "="*80)
print("DIAGNOSIS COMPLETE")
print("="*80)
