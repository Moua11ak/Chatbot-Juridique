#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SCRIPT DE BACKUP - Téléchargement de Mistral-7B-Instruct-v0.3
À utiliser SI Phi-3-mini ne donne pas de résultats satisfaisants
Mistral est optimisé pour le français et excellent pour les questions juridiques
"""

from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

print("="*80)
print("TÉLÉCHARGEMENT DE MISTRAL-7B-INSTRUCT-V0.3 (BACKUP)")
print("="*80)
print("\n⚠️  Ce modèle est PLUS LOURD que Phi-3 (7B vs 3.8B paramètres)")
print("✅ MAIS: Meilleure performance en français et sur les questions juridiques\n")

model_name = "mistralai/Mistral-7B-Instruct-v0.3"

print(f"📥 Téléchargement de {model_name}...")
print("⏳ Cela peut prendre plusieurs minutes selon votre connexion...\n")

try:
    # Télécharger le tokenizer
    print("1/2 Téléchargement du tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    print("✓ Tokenizer téléchargé\n")

    # Télécharger le modèle
    print("2/2 Téléchargement du modèle (7B paramètres)...")
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
        low_cpu_mem_usage=True
    )
    print("✓ Modèle téléchargé\n")

    print("="*80)
    print("✅ TÉLÉCHARGEMENT TERMINÉ AVEC SUCCÈS!")
    print("="*80)
    print("\n📝 PROCHAINES ÉTAPES:")
    print("1. Modifiez graph_rag.py pour utiliser Mistral au lieu de Phi-3")
    print("   Changez: model_name = 'microsoft/Phi-3-mini-4k-instruct'")
    print("   En: model_name = 'mistralai/Mistral-7B-Instruct-v0.3'")
    print("\n2. Relancez les tests avec: python test_phi3_french.py")
    print("   (le script fonctionne aussi avec Mistral)")
    print("\n💡 Mistral utilise un format de prompt différent:")
    print("   [INST] votre question [/INST]")
    print("="*80)

except Exception as e:
    print(f"\n❌ ERREUR lors du téléchargement: {e}")
    print("\n💡 Solutions possibles:")
    print("1. Vérifiez votre connexion internet")
    print("2. Assurez-vous d'avoir assez d'espace disque (≈14 GB)")
    print("3. Essayez: pip install --upgrade transformers torch")
