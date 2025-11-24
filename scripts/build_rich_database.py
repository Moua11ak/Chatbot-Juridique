#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
BUILD RICH DATABASE - Télécharge une base de données complète et enrichie
Télécharge les documents juridiques EU les plus importants avec texte complet
"""

import sys
import time
from pathlib import Path
from eurlex_fetcher_real import RealEURLexFetcher
from loguru import logger

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("="*80)
print("CONSTRUCTION D'UNE BASE DE DONNÉES JURIDIQUE ENRICHIE")
print("="*80)

# Liste des documents juridiques ESSENTIELS de l'UE (CELEX)
ESSENTIAL_DOCUMENTS = {
    # 🔐 PROTECTION DES DONNÉES (priorité absolue)
    "32016R0679": "RGPD - Règlement Général sur la Protection des Données",
    "32016L0680": "Directive Police-Justice (Law Enforcement)",
    "31995L0046": "Directive 95/46/CE (Protection des données - Ancienne)",
    "32002L0058": "Directive ePrivacy (Vie privée et communications électroniques)",

    # 💻 SERVICES NUMÉRIQUES
    "32022R2065": "DSA - Digital Services Act (Loi sur les services numériques)",
    "32022R1925": "DMA - Digital Markets Act (Loi sur les marchés numériques)",
    "32019R1150": "Règlement P2B (Platform-to-Business)",
    "32018R1807": "Règlement sur la libre circulation des données non personnelles",

    # 🛡️ CYBERSÉCURITÉ
    "32019R881": "Cybersecurity Act (Règlement sur la cybersécurité)",
    "32016L1148": "Directive NIS (Network and Information Security)",
    "32022R2554": "DORA - Digital Operational Resilience Act",

    # 🤖 INTELLIGENCE ARTIFICIELLE
    "32024R1689": "AI Act - Règlement sur l'Intelligence Artificielle (2024)",

    # 💳 PAIEMENTS ET FINTECH
    "32015L2366": "DSP2 - Directive sur les services de paiement",
    "32023R1114": "Règlement MiCA (Markets in Crypto-Assets)",

    # 🌍 ENVIRONNEMENT ET ÉNERGIE
    "32023R2055": "Règlement CBAM (Carbon Border Adjustment Mechanism)",
    "32021R1119": "Climate Law - Loi européenne sur le climat",

    # 🏢 CONCURRENCE ET MARCHÉS
    "31989R4064": "Règlement sur les concentrations (Mergers)",
    "32019R1150": "Règlement P2B (Platform to Business)",

    # 📱 TÉLÉCOMMUNICATIONS
    "32018L1972": "Code européen des communications électroniques",

    # 🔒 SÉCURITÉ DES PRODUITS
    "32023R988": "Règlement sur la sécurité générale des produits",

    # 🎭 PROPRIÉTÉ INTELLECTUELLE
    "32019R790": "Directive Copyright (Droit d'auteur dans le marché unique numérique)",

    # ⚖️ CONSOMMATEURS
    "32011L0083": "Directive droits des consommateurs",
    "32005L0029": "Directive sur les pratiques commerciales déloyales",
}

# Documents BONUS (si temps disponible)
BONUS_DOCUMENTS = {
    "32016R679": "RGPD (duplicata)",
    "32004L0018": "Directive services médias audiovisuels",
    "32000L0031": "Directive e-commerce",
    "32009R0924": "Règlement SEPA (paiements)",
}

def download_document(fetcher, celex, description):
    """Télécharge un document unique"""
    try:
        logger.info(f"📥 Téléchargement: {celex} - {description}")
        doc = fetcher.fetch_document_content_direct(celex)

        if doc and doc.get('text'):
            # Sauvegarder en raw
            raw_path = Path(f"data/raw/{celex}.json")
            import json
            with open(raw_path, 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)

            word_count = len(doc['text'].split())
            logger.success(f"✓ {celex}: {len(doc['text']):,} chars, {word_count:,} mots")
            return True, word_count
        else:
            logger.warning(f"⚠️  {celex}: Document vide ou introuvable")
            return False, 0

    except Exception as e:
        logger.error(f"❌ {celex}: Erreur - {e}")
        return False, 0

def main():
    # Initialiser le fetcher
    fetcher = RealEURLexFetcher(Path("data"))

    print(f"\n📊 Documents à télécharger: {len(ESSENTIAL_DOCUMENTS)} essentiels")
    print(f"📊 Documents bonus disponibles: {len(BONUS_DOCUMENTS)}\n")

    # Statistiques
    success_count = 0
    fail_count = 0
    total_words = 0

    # Télécharger documents essentiels
    print("="*80)
    print("PHASE 1: DOCUMENTS ESSENTIELS")
    print("="*80)

    for i, (celex, desc) in enumerate(ESSENTIAL_DOCUMENTS.items(), 1):
        print(f"\n[{i}/{len(ESSENTIAL_DOCUMENTS)}] {desc}")
        success, words = download_document(fetcher, celex, desc)

        if success:
            success_count += 1
            total_words += words
        else:
            fail_count += 1

        # Pause pour ne pas surcharger EUR-Lex
        if i < len(ESSENTIAL_DOCUMENTS):
            time.sleep(2)  # 2 secondes entre chaque requête

    # Demander si on télécharge les bonus
    print(f"\n{'='*80}")
    print("PHASE 2: DOCUMENTS BONUS (OPTIONNEL)")
    print("="*80)
    print(f"\n✅ {success_count} documents essentiels téléchargés")
    print(f"❌ {fail_count} échecs")
    print(f"📝 Total: {total_words:,} mots")

    download_bonus = input("\n❓ Télécharger aussi les documents bonus ? (o/n): ").lower() == 'o'

    if download_bonus:
        print("\n📥 Téléchargement des documents bonus...")
        for celex, desc in BONUS_DOCUMENTS.items():
            success, words = download_document(fetcher, celex, desc)
            if success:
                success_count += 1
                total_words += words
            else:
                fail_count += 1
            time.sleep(2)

    # Résumé final
    print(f"\n{'='*80}")
    print("📊 RÉSUMÉ FINAL")
    print("="*80)
    print(f"\n✅ Documents téléchargés avec succès: {success_count}")
    print(f"❌ Échecs: {fail_count}")
    print(f"📝 Total de mots dans la base: {total_words:,}")
    print(f"📁 Fichiers sauvegardés dans: data/raw/")

    print(f"\n{'='*80}")
    print("🚀 PROCHAINES ÉTAPES")
    print("="*80)
    print("\n1. Traiter les documents:")
    print("   python main.py")
    print("\n2. Tester le système:")
    print("   python test_gemini.py")
    print("\n3. Test complet (15 questions):")
    print("   python test_gemini_comprehensive.py")

    print(f"\n{'='*80}")
    print("✅ BASE DE DONNÉES ENRICHIE CRÉÉE AVEC SUCCÈS!")
    print("="*80)

if __name__ == "__main__":
    main()
