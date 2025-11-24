"""Test Final Complet - Vérification de la qualité des réponses"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from graph_rag import GraphRAGSystem

print("\n" + "="*70)
print("TEST FINAL COMPLET - Qualité des Réponses")
print("="*70)

# Initialiser
print("\n📥 Chargement du système...")
rag = GraphRAGSystem()
rag.load_faiss_index()
print(f"✅ Système prêt! {len(rag.documents)} documents indexés\n")

# Questions de test avec réponses attendues
tests = [
    {
        "question": "Quelles sont les pénalités maximales du RGPD ?",
        "keywords_attendus": ["20 000 000", "20 millions", "4%", "article 83", "amendes"],
        "doc_attendu": "32016R0679"
    },
    {
        "question": "Qu'est-ce qu'une donnée personnelle selon le RGPD ?",
        "keywords_attendus": ["personne physique", "identifiable", "article 4"],
        "doc_attendu": "32016R0679"
    },
    {
        "question": "Quels sont les droits des personnes concernées dans le RGPD ?",
        "keywords_attendus": ["accès", "rectification", "effacement", "portabilité", "opposition"],
        "doc_attendu": "32016R0679"
    },
    {
        "question": "Qu'est-ce que le Digital Services Act (DSA) ?",
        "keywords_attendus": ["services numériques", "plateformes", "2022"],
        "doc_attendu": "32022R2065"
    },
    {
        "question": "Qu'est-ce que le DMA ?",
        "keywords_attendus": ["digital markets", "gatekeepers", "2022"],
        "doc_attendu": "32022R1925"
    }
]

results = []

for i, test in enumerate(tests, 1):
    print(f"\n{'='*70}")
    print(f"TEST {i}/{len(tests)}")
    print(f"Question: {test['question']}")
    print("="*70)

    # Poser la question
    result = rag.answer_question(test['question'])

    # Afficher la réponse complète
    print(f"\n📝 RÉPONSE COMPLÈTE:")
    print("-" * 70)
    print(result['answer'])
    print("-" * 70)

    print(f"\n🎯 Confiance: {result['confidence']:.0%}")

    # Vérifier les mots-clés dans la réponse
    answer_lower = result['answer'].lower()
    keywords_found = []
    keywords_missing = []

    for kw in test['keywords_attendus']:
        if kw.lower() in answer_lower:
            keywords_found.append(kw)
        else:
            keywords_missing.append(kw)

    # Vérifier le document
    print(f"\n📚 Sources:")
    doc_found = False
    for j, source in enumerate(result['sources'][:5], 1):
        marker = "✅" if source['celex'] == test['doc_attendu'] else "  "
        print(f"{marker} {j}. {source['celex']}: {source['title'][:50]}... ({source['relevance_score']:.0%})")
        if source['celex'] == test['doc_attendu']:
            doc_found = True

    # Évaluation
    print(f"\n📊 ÉVALUATION:")
    print(f"  Mots-clés trouvés: {len(keywords_found)}/{len(test['keywords_attendus'])}")
    if keywords_found:
        print(f"    ✅ Présents: {', '.join(keywords_found)}")
    if keywords_missing:
        print(f"    ❌ Manquants: {', '.join(keywords_missing)}")

    if doc_found:
        print(f"  ✅ Document correct trouvé: {test['doc_attendu']}")
    else:
        print(f"  ⚠️  Document correct pas en #1: {test['doc_attendu']}")

    # Score
    keyword_score = len(keywords_found) / len(test['keywords_attendus']) * 100
    doc_score = 100 if doc_found else 0

    # Score pondéré: 70% qualité réponse, 30% document correct
    final_score = (keyword_score * 0.7) + (doc_score * 0.3)

    if final_score >= 70:
        verdict = "✅ EXCELLENT - Réponse correcte et complète"
    elif final_score >= 50:
        verdict = "⚠️  BON - Réponse acceptable"
    else:
        verdict = "❌ INSUFFISANT - Réponse incomplète"

    print(f"\n  Score final: {final_score:.0f}% - {verdict}")

    results.append({
        "question": test['question'][:50],
        "keyword_score": keyword_score,
        "doc_found": doc_found,
        "final_score": final_score,
        "verdict": verdict
    })

# Résumé global
print(f"\n\n{'='*70}")
print("📊 RÉSUMÉ GLOBAL")
print("="*70)

avg_score = sum(r['final_score'] for r in results) / len(results)
excellent_count = sum(1 for r in results if r['final_score'] >= 70)
bon_count = sum(1 for r in results if 50 <= r['final_score'] < 70)
insuffisant_count = sum(1 for r in results if r['final_score'] < 50)

print(f"\n🎯 Score moyen: {avg_score:.0f}%")
print(f"\n📈 Répartition:")
print(f"  ✅ Excellent (≥70%): {excellent_count}/{len(results)}")
print(f"  ⚠️  Bon (50-69%):     {bon_count}/{len(results)}")
print(f"  ❌ Insuffisant (<50%): {insuffisant_count}/{len(results)}")

print(f"\n📋 Détail par question:")
for i, r in enumerate(results, 1):
    icon = "✅" if r['final_score'] >= 70 else "⚠️" if r['final_score'] >= 50 else "❌"
    print(f"  {icon} Q{i}: {r['final_score']:.0f}% - {r['question']}")

print(f"\n{'='*70}")

if avg_score >= 70:
    print("🎉 VERDICT: Le système fonctionne TRÈS BIEN!")
    print("   Les réponses sont correctes et complètes.")
    print("   ✅ PRÊT POUR LA LIVRAISON!")
elif avg_score >= 50:
    print("⚠️  VERDICT: Le système fonctionne CORRECTEMENT")
    print("   Les réponses sont acceptables mais perfectibles.")
    print("   ✅ Peut être livré avec améliorations futures.")
else:
    print("❌ VERDICT: Le système a des PROBLÈMES")
    print("   Les réponses sont souvent incorrectes ou incomplètes.")
    print("   ⚠️  Nécessite des améliorations avant livraison.")

print("="*70 + "\n")
