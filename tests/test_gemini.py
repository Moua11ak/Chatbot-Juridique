#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST GEMINI API - Questions juridiques en français
Test rapide avec l'API Gemini de Google
"""

import sys
import time

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from graph_rag import GraphRAGSystem

print('='*80)
print('TEST GEMINI API - Questions juridiques RGPD en français')
print('='*80)

rag = GraphRAGSystem()
rag.load_faiss_index()

# Tests en français
questions = [
    "Quelles sont les pénalités du RGPD ?",
    "Quels droits ont les personnes concernées selon le RGPD ?",
    "Qu'est-ce qu'une donnée personnelle selon le droit européen ?"
]

print(f'\nMode: {"✅ Gemini API" if rag.use_gemini else "❌ Local Model"}\n')

for i, question in enumerate(questions, 1):
    print(f'\n{"="*80}')
    print(f'Question {i}/{len(questions)}: {question}')
    print('='*80)

    start = time.time()
    result = rag.answer_question(question)
    elapsed = time.time() - start

    print(f'\n✅ Réponse:')
    print(result['answer'])
    print(f'\n📊 Confiance: {result["confidence"]:.0%}')
    print(f'⏱️  Temps: {elapsed:.2f}s')

    # Afficher les documents sources
    if result.get('sources'):
        print(f'\n📚 Documents utilisés:')
        for idx, source in enumerate(result['sources'][:3], 1):
            print(f'  {idx}. {source["celex"]} - {source["title"][:50]}...')
            print(f'     Pertinence: {source.get("relevance_score", 0):.0%}')

print(f'\n{"="*80}')
print('✅ Tests terminés!')
print('='*80)
