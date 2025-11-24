# Legal Document QA System with Graph-RAG

Système de questions-réponses juridiques utilisant Graph-RAG pour les réglementations européennes (RGPD, DSA, DMA, etc.)

## Architecture

```
User Question (FR/EN)
      ↓
[1] Document Retrieval (FAISS + Graph Expansion)
      ↓
[2] Context Preparation (Intelligent Article Targeting)
      ↓
[3] Answer Generation (Gemini API / Phi-3 / Mistral)
      ↓
User Answer with Sources
```

## Configuration Rapide

### 1. Installation

```bash
pip install -r requirements.txt
```

### 2. Configuration du Modèle

Éditez `config.py`:

```python
API_CONFIG = {
    "use_gemini": True,  # True = Gemini API, False = Local Model
    "gemini_api_key": "VOTRE_CLE_API"
}

MODEL_CONFIG = {
    "local_model": "phi3",  # Options: "phi3" ou "mistral"
}
```

### 3. Test Rapide

**Avec Gemini API (Rapide, Recommandé):**
```bash
python test_gemini.py
```

**Avec Modèle Local (Phi-3):**
1. Changez `use_gemini: False` dans config.py
2. `python test_phi3_french.py`

## Structure du Projet

```
Graph/
├── config.py                 # Configuration centrale
├── graph_rag.py             # Système RAG principal
├── nlp_processor.py         # Embeddings & NLP
├── graph_builder.py         # Graph de connaissances
├── eurlex_fetcher_real.py   # Collecte EUR-Lex
├── chatbot.py              # Interface chatbot
├── app.py                  # Interface web
│
├── test_gemini.py          # Test avec Gemini API
├── test_phi3_french.py     # Test avec Phi-3 local
│
├── download_model.py        # Télécharger Phi-3
├── download_mistral_backup.py  # Télécharger Mistral
│
├── data/
│   ├── processed/          # Documents traités
│   ├── embeddings/         # Index FAISS
│   └── graphs/             # Graph de connaissances
│
├── _archive/               # Anciens fichiers (ne pas utiliser)
└── venv/                   # Environnement virtuel
```

## Comparaison des Modèles

| Modèle | Vitesse | Qualité FR | Coût | Recommandation |
|--------|---------|------------|------|----------------|
| **Gemini API** | ⚡⚡⚡ (1-2s) | ⭐⭐⭐⭐⭐ | $ (API) | ✅ **Production** |
| **Phi-3-mini** | ⚡ (GPU: 5s, CPU: 60s+) | ⭐⭐⭐⭐ | Gratuit | ✅ Développement |
| **Mistral-7B** | ⚡ (GPU: 10s, CPU: très lent) | ⭐⭐⭐⭐⭐ | Gratuit | ⚠️ GPU uniquement |

## Changer de Modèle

### Passer à Gemini API (Recommandé)
```python
# Dans config.py
API_CONFIG = {
    "use_gemini": True,
    "gemini_api_key": "VOTRE_CLE"
}
```

### Passer à Phi-3 Local
```python
# Dans config.py
API_CONFIG = {"use_gemini": False}
MODEL_CONFIG = {"local_model": "phi3"}
```

### Passer à Mistral Local
```python
# Dans config.py
API_CONFIG = {"use_gemini": False}
MODEL_CONFIG = {"local_model": "mistral"}
```
Puis: `python download_mistral_backup.py`

## Tests

### Test Gemini (3 questions, ~5 secondes)
```bash
python test_gemini.py
```

### Test Phi-3 (5 questions, plusieurs minutes sur CPU)
```bash
python test_phi3_french.py
```

## Questions Exemples

```python
questions = [
    "Quelles sont les pénalités du RGPD ?",
    "Quels droits ont les personnes concernées selon le RGPD ?",
    "Qu'est-ce qu'une donnée personnelle ?",
    "Qui est le responsable du traitement ?",
    "Qu'est-ce que le consentement selon le RGPD ?"
]
```

## Développement

### Collecter de nouveaux documents EUR-Lex
```bash
python eurlex_fetcher_real.py
```

### Lancer l'interface web
```bash
python app.py
```

### Lancer le chatbot CLI
```bash
python chatbot.py
```

## Dépendances Principales

- `transformers` - Modèles Phi-3/Mistral
- `google-generativeai` - Gemini API
- `faiss-cpu` - Recherche vectorielle
- `sentence-transformers` - Embeddings
- `torch` - Deep learning
- `flask` - Interface web

## Troubleshooting

### "Out of Memory" avec Phi-3/Mistral
➜ Utilisez Gemini API (`use_gemini: True`)

### Réponses trop lentes
➜ Activez Gemini API ou utilisez une GPU

### Erreur Gemini API
➜ Vérifiez votre clé API dans `config.py`

## Archive

Le dossier `_archive/` contient les anciens fichiers de développement.
Ne pas les utiliser en production.

## Auteurs

Projet développé pour l'analyse juridique des réglementations européennes.
