#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST COMPLET GEMINI - Plus de questions juridiques en français
Tests approfondis sur RGPD, DSA, DMA, etc.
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
print('TEST COMPLET GEMINI API - Questions juridiques européennes')
print('='*80)

rag = GraphRAGSystem()
rag.load_faiss_index()

# 15 questions couvrant différents règlements EU
questions = [
    # RGPD - Questions détaillées
    "Quelles sont les pénalités maximales prévues par le RGPD ?",
    "Quels sont les droits des personnes concernées selon le RGPD ?",
    "Qu'est-ce qu'une donnée personnelle selon le RGPD ?",
    "Qui est le responsable du traitement selon le RGPD ?",
    "Qu'est-ce que le consentement valide selon le RGPD ?",
    "Quelles sont les obligations du sous-traitant selon le RGPD ?",
    "Qu'est-ce qu'une violation de données personnelles ?",

    # DSA - Digital Services Act
    "Qu'est-ce que le Digital Services Act (DSA) ?",
    "Quelles sont les obligations des plateformes en ligne selon le DSA ?",

    # DMA - Digital Markets Act
    "Qu'est-ce que le Digital Markets Act (DMA) ?",
    "Qui est considéré comme gatekeeper selon le DMA ?",

    # Autres
    "Qu'est-ce que la directive ePrivacy ?",
    "Quels sont les principes de protection des données ?",
    "Qu'est-ce que le droit à l'oubli ?",
    "Quelles sont les bases légales du traitement des données ?",
]

print(f'\nMode: {"✅ Gemini API" if rag.use_gemini else "❌ Local Model"}')
print(f'Total questions: {len(questions)}\n')

results = []

for i, question in enumerate(questions, 1):
    print(f'\n{"="*80}')
    print(f'Question {i}/{len(questions)}: {question}')
    print('='*80)

    start = time.time()
    result = rag.answer_question(question)
    elapsed = time.time() - start

    answer = result['answer']
    print(f'\n✅ Réponse:')
    print(answer[:300] + "..." if len(answer) > 300 else answer)

    print(f'\n📊 Stats:')
    print(f'  Confiance: {result["confidence"]:.0%}')
    print(f'  Temps: {elapsed:.2f}s')
    print(f'  Longueur: {len(answer)} caractères')

    # Documents sources
    if result.get('sources'):
        print(f'  📚 Document principal: {result["sources"][0]["celex"]} ({result["sources"][0]["relevance_score"]:.0%})')

    results.append({
        'question': question,
        'confidence': result['confidence'],
        'time': elapsed,
        'length': len(answer),
        'source': result['sources'][0]['celex'] if result.get('sources') else 'N/A'
    })

print(f'\n{"="*80}')
print('📈 STATISTIQUES GLOBALES')
print('='*80)

avg_confidence = sum(r['confidence'] for r in results) / len(results)
avg_time = sum(r['time'] for r in results) / len(results)
avg_length = sum(r['length'] for r in results) / len(results)

print(f'\n📊 Moyennes:')
print(f'  Confiance: {avg_confidence:.0%}')
print(f'  Temps: {avg_time:.2f}s')
print(f'  Longueur réponse: {avg_length:.0f} caractères')

print(f'\n📚 Documents les plus utilisés:')
from collections import Counter
sources = [r['source'] for r in results]
for doc, count in Counter(sources).most_common(5):
    print(f'  {doc}: {count} fois ({count/len(results)*100:.0f}%)')

print(f'\n✅ Test complet terminé! {len(results)} questions traitées.')
print('='*80)
