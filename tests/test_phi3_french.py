#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST PHI-3-MINI MODEL - Tests en français pour questions juridiques
Évaluation de la précision sur des questions RGPD/GDPR en français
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
print('TEST PHI-3-MINI (3.8B params) - Questions juridiques en français')
print('=' * 80)

rag = GraphRAGSystem()
rag.load_faiss_index()

# Tests critiques en FRANÇAIS pour évaluer Phi-3
tests = [
    (
        'Quelles sont les pénalités du RGPD ?',
        ['amende', 'million', '20', '4%', 'pénalité', 'administrative', 'chiffre d\'affaires', 'sanction']
    ),
    (
        'Quels droits ont les personnes concernées selon le RGPD ?',
        ['accès', 'effacement', 'rectification', 'portabilité', 'opposition', 'droit']
    ),
    (
        'Qu\'est-ce qu\'une donnée personnelle selon le droit européen ?',
        ['personne', 'identifiée', 'identifiable', 'individu', 'relative', 'donnée']
    ),
    (
        'Qui est le responsable du traitement dans le RGPD ?',
        ['responsable', 'traitement', 'détermine', 'finalités', 'moyens', 'controller']
    ),
    (
        'Qu\'est-ce que le consentement selon le RGPD ?',
        ['libre', 'spécifique', 'éclairé', 'univoque', 'volonté', 'consentement']
    )
]

results = []

for i, (question, keywords) in enumerate(tests, 1):
    print(f'\n{"="*80}')
    print(f'TEST {i}/{len(tests)}: {question}')
    print('=' * 80)

    start = time.time()
    result = rag.answer_question(question)
    elapsed = time.time() - start

    answer = result['answer']
    print(f'\n✅ Réponse ({len(answer)} caractères):')
    print(answer)

    # Analyse des mots-clés
    answer_lower = answer.lower()
    found_kw = [kw for kw in keywords if kw in answer_lower]
    kw_rate = len(found_kw) / len(keywords) if keywords else 0

    print(f'\n📊 Métriques:')
    print(f'  ⏱️  Temps: {elapsed:.1f}s')
    print(f'  🎯 Confiance: {result["confidence"]:.0%}')
    print(f'  🔑 Mots-clés: {len(found_kw)}/{len(keywords)} ({kw_rate:.0%})')
    print(f'  ✓  Trouvés: {", ".join(found_kw) if found_kw else "AUCUN"}')
    if result['sources']:
        print(f'  📄 Source: {result["sources"][0]["celex"]}')

    verdict = "✅ CORRECT" if kw_rate >= 0.4 else "❌ INCOMPLET/INCORRECT"
    print(f'  🏆 VERDICT: {verdict}')

    results.append({
        'question': question,
        'correct': kw_rate >= 0.4,
        'keyword_rate': kw_rate,
        'confidence': result['confidence'],
        'time': elapsed,
        'answer_length': len(answer)
    })

print(f'\n{"="*80}')
print('📈 RÉSUMÉ DES PERFORMANCES PHI-3-MINI')
print('=' * 80)

correct_count = sum(1 for r in results if r['correct'])
avg_kw_rate = sum(r['keyword_rate'] for r in results) / len(results) if results else 0
avg_confidence = sum(r['confidence'] for r in results) / len(results) if results else 0
avg_time = sum(r['time'] for r in results) / len(results) if results else 0
avg_length = sum(r['answer_length'] for r in results) / len(results) if results else 0

print(f'\n🎯 Taux de réussite: {correct_count}/{len(results)} ({correct_count/len(results)*100:.0f}%)')
print(f'🔑 Correspondance moyenne des mots-clés: {avg_kw_rate:.0%}')
print(f'📊 Confiance moyenne: {avg_confidence:.0%}')
print(f'⏱️  Temps de réponse moyen: {avg_time:.1f}s')
print(f'📝 Longueur moyenne des réponses: {avg_length:.0f} caractères')

# Évaluation finale
if correct_count == len(results):
    print('\n🎉 EXCELLENT! Tous les tests sont réussis!')
    print('✅ Phi-3-mini est adapté pour votre chatbot juridique français')
elif correct_count >= len(results) * 0.6:
    print(f'\n⚠️  BON MAIS AMÉLIORABLE: {len(results) - correct_count} test(s) échoué(s)')
    print('💡 Phi-3-mini fonctionne correctement. Affinez les prompts si nécessaire.')
else:
    print(f'\n❌ INSUFFISANT: {len(results) - correct_count} test(s) échoué(s)')
    print('💡 Recommandation: Envisagez Mistral-7B-Instruct-v0.3 pour de meilleures performances en français')

print('=' * 80)
