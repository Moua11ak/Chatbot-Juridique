#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST FLAN-T5-LARGE MODEL - Quick 3-question accuracy test
"""

import sys
import time

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from graph_rag import GraphRAGSystem

print('=' * 80)
print('TESTING FLAN-T5-LARGE (780M params) WITH IMPROVED PROMPTING')
print('=' * 80)

rag = GraphRAGSystem()
rag.load_faiss_index()

# Test 3 critical questions
tests = [
    ('What are the GDPR penalties?', ['fine', 'million', '20', '4%', 'penalty', 'administrative']),
    ('What rights do data subjects have under GDPR?', ['access', 'erasure', 'rectification', 'portability', 'object']),
    ('What is personal data under EU law?', ['personal', 'identified', 'individual', 'relating', 'data'])
]

results = []

for i, (q, keywords) in enumerate(tests, 1):
    print(f'\n{"="*80}')
    print(f'TEST {i}/3: {q}')
    print('=' * 80)

    start = time.time()
    result = rag.answer_question(q)
    elapsed = time.time() - start

    answer = result['answer']
    print(f'\nAnswer ({len(answer)} chars):')
    print(answer)

    # Keyword analysis
    answer_lower = answer.lower()
    found_kw = [kw for kw in keywords if kw in answer_lower]
    kw_rate = len(found_kw) / len(keywords)

    print(f'\nMetrics:')
    print(f'  Time: {elapsed:.1f}s')
    print(f'  Confidence: {result["confidence"]:.0%}')
    print(f'  Keywords: {len(found_kw)}/{len(keywords)} ({kw_rate:.0%})')
    print(f'  Found: {", ".join(found_kw) if found_kw else "NONE"}')
    print(f'  Source: {result["sources"][0]["celex"]}')

    verdict = "✅ CORRECT" if kw_rate >= 0.5 else "❌ INCORRECT/INCOMPLETE"
    print(f'  VERDICT: {verdict}')

    results.append({
        'question': q,
        'correct': kw_rate >= 0.5,
        'keyword_rate': kw_rate,
        'confidence': result['confidence'],
        'time': elapsed
    })

print(f'\n{"="*80}')
print('SUMMARY')
print('=' * 80)

correct_count = sum(1 for r in results if r['correct'])
avg_kw_rate = sum(r['keyword_rate'] for r in results) / len(results)
avg_confidence = sum(r['confidence'] for r in results) / len(results)
avg_time = sum(r['time'] for r in results) / len(results)

print(f'\nSuccess Rate: {correct_count}/{len(results)} ({correct_count/len(results)*100:.0f}%)')
print(f'Avg Keyword Match: {avg_kw_rate:.0%}')
print(f'Avg Confidence: {avg_confidence:.0%}')
print(f'Avg Response Time: {avg_time:.1f}s')

if correct_count == len(results):
    print('\n🎉 ALL TESTS PASSED! System is accurate and ready!')
else:
    print(f'\n⚠️  {len(results) - correct_count} test(s) failed. Further improvements needed.')

print('=' * 80)
