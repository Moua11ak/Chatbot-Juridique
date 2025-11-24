#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST EXHAUSTIF - Toutes les questions de la banque
Teste le système avec différentes catégories de questions
"""

import sys
import time
import json
from pathlib import Path

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from graph_rag import GraphRAGSystem
from collections import defaultdict

print('='*80)
print('TEST EXHAUSTIF - Banque de Questions Juridiques EU')
print('='*80)

# Initialiser le système
rag = GraphRAGSystem()
rag.load_faiss_index()

# Catégoriser les questions par thème
QUESTION_CATEGORIES = {
    "RGPD - Général": [
        "Qu'est-ce que le RGPD et quand est-il entré en vigueur ?",
        "Quel est le champ d'application territorial du RGPD ?",
        "Quels sont les principes fondamentaux de la protection des données selon le RGPD ?",
        "Qu'est-ce qu'une donnée personnelle selon le RGPD ?",
    ],

    "RGPD - Droits des Personnes": [
        "Quels sont les droits des personnes concernées selon le RGPD ?",
        "Qu'est-ce que le droit d'accès selon le RGPD ?",
        "Qu'est-ce que le droit à l'effacement (droit à l'oubli) ?",
        "Qu'est-ce que le droit à la portabilité des données ?",
    ],

    "RGPD - Bases Légales": [
        "Quelles sont les bases légales du traitement des données personnelles ?",
        "Qu'est-ce que le consentement valide selon le RGPD ?",
        "Qu'est-ce que l'intérêt légitime comme base légale ?",
    ],

    "RGPD - Sécurité": [
        "Qu'est-ce qu'une violation de données personnelles ?",
        "Dans quel délai faut-il notifier une violation de données à l'autorité ?",
        "Quelles mesures de sécurité le RGPD exige-t-il ?",
    ],

    "RGPD - Sanctions": [
        "Quelles sont les pénalités maximales prévues par le RGPD ?",
        "Quelles sont les amendes pour violation des droits des personnes ?",
        "Qui peut imposer des sanctions selon le RGPD ?",
    ],

    "RGPD - Acteurs": [
        "Qui est le responsable du traitement selon le RGPD ?",
        "Qui est le sous-traitant selon le RGPD ?",
        "Quelles sont les obligations du sous-traitant selon le RGPD ?",
        "Qu'est-ce qu'un délégué à la protection des données (DPO) ?",
    ],

    "RGPD - Transferts Internationaux": [
        "Quelles sont les règles pour transférer des données hors UE ?",
        "Qu'est-ce qu'une décision d'adéquation ?",
        "Qu'est-ce que les clauses contractuelles types ?",
    ],

    "DSA - Digital Services Act": [
        "Qu'est-ce que le Digital Services Act (DSA) ?",
        "Quelles sont les obligations des plateformes en ligne selon le DSA ?",
        "Quelles sont les obligations des très grandes plateformes (VLOP) ?",
        "Quelles sont les règles sur les contenus illégaux selon le DSA ?",
        "Quelles sont les sanctions prévues par le DSA ?",
    ],

    "DMA - Digital Markets Act": [
        "Qu'est-ce que le Digital Markets Act (DMA) ?",
        "Qui est considéré comme gatekeeper selon le DMA ?",
        "Quels sont les critères pour être désigné gatekeeper ?",
        "Quelles sont les obligations des gatekeepers ?",
        "Quelles sont les sanctions pour non-respect du DMA ?",
    ],

    "ePrivacy": [
        "Qu'est-ce que la directive ePrivacy ?",
        "Quelles sont les règles sur les cookies selon ePrivacy ?",
        "Qu'est-ce qu'un consentement valide pour les cookies ?",
        "Quelles sont les règles sur le marketing par email ?",
    ],

    "Cybersécurité": [
        "Qu'est-ce que le Cybersecurity Act ?",
        "Qu'est-ce que la directive NIS ?",
        "Qu'est-ce que le règlement DORA ?",
        "Quelles sont les obligations de résilience opérationnelle selon DORA ?",
    ],

    "Intelligence Artificielle": [
        "Qu'est-ce que l'AI Act ?",
        "Quels sont les systèmes d'IA interdits selon l'AI Act ?",
        "Qu'est-ce qu'un système d'IA à haut risque ?",
        "Quelles sont les sanctions prévues par l'AI Act ?",
    ],

    "Fintech": [
        "Qu'est-ce que la directive DSP2 ?",
        "Qu'est-ce que l'authentification forte du client ?",
        "Qu'est-ce que le règlement MiCA ?",
        "Qu'est-ce qu'un crypto-actif selon MiCA ?",
    ],

    "Questions Transversales": [
        "Quelle est la différence entre RGPD et ePrivacy ?",
        "Quelle est la différence entre DSA et DMA ?",
        "Comment le RGPD et l'AI Act interagissent-ils ?",
        "Qu'est-ce que le Comité Européen de la Protection des Données (CEPD) ?",
    ],
}

def test_category(category_name, questions, rag_system):
    """Teste une catégorie de questions"""
    print(f"\n{'='*80}")
    print(f"📂 CATÉGORIE: {category_name}")
    print(f"{'='*80}")
    print(f"Questions: {len(questions)}\n")

    results = []

    for i, question in enumerate(questions, 1):
        print(f"\n[{i}/{len(questions)}] {question}")

        try:
            start = time.time()
            result = rag_system.answer_question(question)
            elapsed = time.time() - start

            answer = result['answer']
            confidence = result['confidence']

            # Afficher aperçu de la réponse
            preview = answer[:150] + "..." if len(answer) > 150 else answer
            print(f"✓ {preview}")
            print(f"  Confiance: {confidence:.0%} | Temps: {elapsed:.2f}s")

            # Source principale
            if result.get('sources'):
                main_source = result['sources'][0]
                print(f"  📚 Source: {main_source['celex']} ({main_source.get('relevance_score', 0):.0%})")

            results.append({
                'question': question,
                'answer': answer,
                'confidence': confidence,
                'time': elapsed,
                'length': len(answer),
                'source': result['sources'][0]['celex'] if result.get('sources') else 'N/A',
                'success': True
            })

        except Exception as e:
            print(f"❌ Erreur: {e}")
            results.append({
                'question': question,
                'success': False,
                'error': str(e)
            })

        # Pause entre questions (rate limiting Gemini)
        if i < len(questions):
            time.sleep(0.5)

    return results

def print_category_summary(category_name, results):
    """Affiche le résumé d'une catégorie"""
    successful = [r for r in results if r.get('success', False)]

    if not successful:
        print(f"\n⚠️  Aucune réponse réussie pour {category_name}")
        return

    avg_confidence = sum(r['confidence'] for r in successful) / len(successful)
    avg_time = sum(r['time'] for r in successful) / len(successful)
    avg_length = sum(r['length'] for r in successful) / len(successful)

    print(f"\n📊 Résumé {category_name}:")
    print(f"  ✓ Réussies: {len(successful)}/{len(results)}")
    print(f"  Confiance moyenne: {avg_confidence:.0%}")
    print(f"  Temps moyen: {avg_time:.2f}s")
    print(f"  Longueur moyenne: {avg_length:.0f} caractères")

def main():
    """Exécute tous les tests"""

    print(f"\n🎯 Mode: {'✅ Gemini API' if rag.use_gemini else '❌ Local Model'}")

    total_questions = sum(len(questions) for questions in QUESTION_CATEGORIES.values())
    print(f"📊 Total de questions à traiter: {total_questions}")
    print(f"📂 Catégories: {len(QUESTION_CATEGORIES)}\n")

    # Demander mode de test
    print("Choisissez le mode de test:")
    print("1. Test rapide (5 questions par catégorie)")
    print("2. Test moyen (toutes les questions des catégories principales)")
    print("3. Test exhaustif (TOUTES les questions)")
    print("4. Test personnalisé (choisir les catégories)")

    choice = input("\nVotre choix (1-4): ").strip()

    all_results = {}
    categories_to_test = []

    if choice == "1":
        # Test rapide: premières questions de chaque catégorie
        print("\n🚀 Mode: Test Rapide")
        for cat_name, questions in QUESTION_CATEGORIES.items():
            categories_to_test.append((cat_name, questions[:2]))  # 2 premières questions

    elif choice == "2":
        # Test moyen: toutes les questions des catégories principales
        print("\n🚀 Mode: Test Moyen")
        main_categories = ["RGPD - Général", "RGPD - Droits des Personnes", "RGPD - Sanctions",
                          "DSA - Digital Services Act", "DMA - Digital Markets Act", "ePrivacy"]
        for cat_name in main_categories:
            if cat_name in QUESTION_CATEGORIES:
                categories_to_test.append((cat_name, QUESTION_CATEGORIES[cat_name]))

    elif choice == "3":
        # Test exhaustif: toutes les questions
        print("\n🚀 Mode: Test Exhaustif")
        print("⚠️  Cela peut prendre 30-60 minutes!")
        confirm = input("Continuer? (o/n): ").lower()
        if confirm != 'o':
            print("Test annulé.")
            return
        categories_to_test = list(QUESTION_CATEGORIES.items())

    elif choice == "4":
        # Test personnalisé
        print("\n🚀 Mode: Test Personnalisé")
        print("\nCatégories disponibles:")
        for i, cat_name in enumerate(QUESTION_CATEGORIES.keys(), 1):
            print(f"{i}. {cat_name} ({len(QUESTION_CATEGORIES[cat_name])} questions)")

        selected = input("\nNuméros des catégories (ex: 1,2,5): ").strip()
        selected_indices = [int(x.strip()) for x in selected.split(',')]
        cat_list = list(QUESTION_CATEGORIES.items())

        for idx in selected_indices:
            if 1 <= idx <= len(cat_list):
                categories_to_test.append(cat_list[idx-1])

    else:
        print("Choix invalide. Test annulé.")
        return

    # Exécuter les tests
    total_start = time.time()

    for cat_name, questions in categories_to_test:
        results = test_category(cat_name, questions, rag)
        all_results[cat_name] = results
        print_category_summary(cat_name, results)

    total_elapsed = time.time() - total_start

    # Résumé global
    print(f"\n{'='*80}")
    print("📈 RÉSUMÉ GLOBAL")
    print('='*80)

    total_tested = sum(len(results) for results in all_results.values())
    total_successful = sum(len([r for r in results if r.get('success', False)])
                          for results in all_results.values())

    print(f"\n✅ Questions traitées: {total_successful}/{total_tested}")
    print(f"⏱️  Temps total: {total_elapsed/60:.1f} minutes")

    # Statistiques par catégorie
    print("\n📊 Statistiques par catégorie:")
    for cat_name, results in all_results.items():
        successful = [r for r in results if r.get('success', False)]
        if successful:
            avg_conf = sum(r['confidence'] for r in successful) / len(successful)
            print(f"  {cat_name}: {len(successful)}/{len(results)} réussies (confiance: {avg_conf:.0%})")

    # Documents les plus utilisés
    print("\n📚 Documents les plus utilisés:")
    all_sources = []
    for results in all_results.values():
        all_sources.extend([r['source'] for r in results if r.get('success') and r.get('source') != 'N/A'])

    from collections import Counter
    for doc, count in Counter(all_sources).most_common(10):
        print(f"  {doc}: {count} fois ({count/len(all_sources)*100:.1f}%)")

    # Sauvegarder les résultats
    output_file = Path("test_results_comprehensive.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'categories': all_results,
            'summary': {
                'total_tested': total_tested,
                'total_successful': total_successful,
                'total_time': total_elapsed,
                'mode': rag.use_gemini
            }
        }, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Résultats sauvegardés dans: {output_file}")

    print(f"\n{'='*80}")
    print("✅ TEST TERMINÉ!")
    print('='*80)

if __name__ == "__main__":
    main()
