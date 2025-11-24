# 🚀 COMMANDES COMPLÈTES - Workflow du Projet

## 📋 Table des Matières
1. [Installation](#installation)
2. [Configuration](#configuration)
3. [Téléchargement des Documents](#téléchargement-des-documents)
4. [Traitement des Données](#traitement-des-données)
5. [Tests](#tests)
6. [Utilisation](#utilisation)
7. [Maintenance](#maintenance)

---

## 🔧 Installation

### Étape 1: Créer l'Environnement Virtuel
```bash
# Naviguer vers le projet
cd "/mnt/c/Users/SEMAH KADRI/OneDrive - Value Digital Services/Bureau/Graph"

# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
venv\Scripts\activate

# Activer l'environnement (Linux/Mac)
source venv/bin/activate
```

### Étape 2: Installer les Dépendances
```bash
# Installer toutes les dépendances
pip install -r requirements.txt

# Vérifier l'installation
python -c "import torch; import transformers; import google.generativeai; print('✓ Tout installé')"
```

### Étape 3: Vérifier la Configuration
```bash
# Afficher le statut des données
python main.py --status
```

**Sortie attendue:**
```
📥 Raw documents:        64
⚙️  Processed documents:  10
🕸️  Knowledge graph:      ✓ Built
🔍 RAG index:            ✓ Built
```

---

## ⚙️ Configuration

### Vérifier la Configuration Gemini API
```bash
# Éditer config.py et vérifier:
# API_CONFIG["gemini_api_key"] = "AIzaSyDXux2ueGIJgBR7_sbS6-Vtr7u5sI2TSUU"
# API_CONFIG["use_gemini"] = True

cat config.py | grep -A 5 "API_CONFIG"
```

---

## 📥 Téléchargement des Documents

### Option A: Utiliser les Documents Existants (Recommandé)
Vous avez déjà **64 documents** téléchargés dans `data/raw/`.
Passez directement au [Traitement des Données](#traitement-des-données).

### Option B: Télécharger Plus de Documents (25+ essentiels)
```bash
# Télécharger base enrichie (15-30 minutes)
python scripts/build_rich_database.py

# Le script demandera si vous voulez aussi les documents bonus
# Entrer 'o' pour oui, 'n' pour non
```

**Documents téléchargés:**
- RGPD, DSA, DMA
- AI Act 2024, DORA, Cybersecurity Act
- MiCA, DSP2, Climate Law
- Et 15+ autres documents importants

---

## 🔄 Traitement des Données

### Pipeline Complet (Automatique)
```bash
# Traiter TOUS les documents raw (64 docs)
python main.py --step process

# Construire le graphe de connaissances
python main.py --step graph

# Construire l'index FAISS
python main.py --step index
```

**Durée totale**: 10-20 minutes pour 64 documents

### Pipeline Complet en Une Commande
```bash
# Tout faire d'un coup (fetch + process + graph + index)
python main.py --full
```

### Étapes Individuelles

#### 1. Traiter les Documents Raw
```bash
python main.py --step process
```
**Durée**: 5-10 minutes pour 64 documents
**Entrée**: `data/raw/*.json` (64 fichiers)
**Sortie**: `data/processed/*.json` (64 fichiers)

#### 2. Construire le Graphe de Connaissances
```bash
python main.py --step graph
```
**Durée**: 2-5 minutes
**Sortie**: `data/graphs/knowledge_graph.json`

#### 3. Construire l'Index FAISS
```bash
python main.py --step index
```
**Durée**: 2-5 minutes
**Sortie**: `data/embeddings/faiss_index.bin`

---

## 🧪 Tests

### Test 1: Test Rapide (3 questions)
```bash
# Test avec 3 questions RGPD
python tests/test_gemini.py
```

**Durée**: ~10 secondes
**Questions testées**: Pénalités RGPD, Droits des personnes, Données personnelles

**Sortie attendue:**
```
================================================================================
TEST GEMINI API - Questions juridiques européennes
================================================================================

Question 1/3: Quelles sont les pénalités du RGPD ?

✅ Réponse:
Selon le RGPD (Règlement 2016/679), l'Article 83 prévoit des amendes...

📊 Stats:
  Confiance: 95%
  Temps: 1.23s
  📚 Document principal: 32016R0679 (98%)
```

---

### Test 2: Test Approfondi (15 questions)
```bash
# Test complet avec statistiques
python tests/test_gemini_comprehensive.py
```

**Durée**: ~30 secondes
**Questions testées**: RGPD, DSA, DMA, ePrivacy (15 questions)

**Sortie attendue:**
```
📈 STATISTIQUES GLOBALES
================================================================================

📊 Moyennes:
  Confiance: 92%
  Temps: 1.45s
  Longueur réponse: 287 caractères

📚 Documents les plus utilisés:
  32016R0679: 9 fois (60%)   ← RGPD
  32022R2065: 3 fois (20%)   ← DSA
  32022R1925: 2 fois (13%)   ← DMA
```

---

### Test 3: Test Exhaustif (185 questions disponibles)
```bash
# Test avec menu interactif
python tests/test_all_questions.py
```

**Menu:**
```
Choisissez le mode de test:
1. Test rapide (5 questions par catégorie) - 5 minutes
2. Test moyen (toutes les questions principales) - 15 minutes
3. Test exhaustif (TOUTES les 185 questions) - 60 minutes
4. Test personnalisé (choisir les catégories)

Votre choix (1-4):
```

**Fichiers de sortie:**
- `test_results_comprehensive.json` - Résultats détaillés en JSON

---

### Test 4: Tester une Question Unique
```bash
# Ouvrir Python interactif
python

# Dans Python:
from graph_rag import GraphRAGSystem
rag = GraphRAGSystem()
rag.load_faiss_index()

# Poser une question
result = rag.answer_question("Quelles sont les pénalités du RGPD ?")
print(result['answer'])
print(f"Confiance: {result['confidence']:.0%}")
```

---

## 💻 Utilisation

### Mode Chatbot Interactif
```bash
# Lancer le chatbot
python main.py --step chatbot
```

**Interface:**
```
Chatbot prêt ! Posez vos questions juridiques EU.
Tapez 'exit' pour quitter.

Vous: Quelles sont les pénalités du RGPD ?
Bot: Selon le RGPD (Règlement 2016/679), Article 83...

Vous: Qu'est-ce que le DSA ?
Bot: Selon le Digital Services Act (Règlement 2022/2065)...
```

---

### Mode API (Programmation)
```python
from graph_rag import GraphRAGSystem

# Initialiser le système
rag = GraphRAGSystem()
rag.load_faiss_index()

# Poser une question
result = rag.answer_question("Qu'est-ce que le RGPD ?")

# Accéder à la réponse
print(result['answer'])
print(f"Confiance: {result['confidence']:.0%}")

# Accéder aux sources
for source in result['sources']:
    print(f"- {source['celex']}: {source['title']}")
    print(f"  Pertinence: {source['relevance_score']:.0%}")
```

---

## 🔍 Vérifications et Diagnostics

### Vérifier les Documents Disponibles
```bash
# Compter les documents raw
ls data/raw/*.json | wc -l

# Compter les documents processed
ls data/processed/*.json | wc -l

# Afficher la taille des fichiers
ls -lh data/raw/ | head -20
```

### Vérifier l'Index FAISS
```bash
# Vérifier que l'index existe
ls -lh data/embeddings/faiss_index.bin

# Tester le chargement de l'index
python -c "from graph_rag import GraphRAGSystem; rag = GraphRAGSystem(); rag.load_faiss_index(); print('✓ Index chargé')"
```

### Vérifier la Configuration Gemini
```bash
# Test Gemini API
python -c "import google.generativeai as genai; genai.configure(api_key='AIzaSyDXux2ueGIJgBR7_sbS6-Vtr7u5sI2TSUU'); model = genai.GenerativeModel('gemini-2.5-flash'); response = model.generate_content('Hello'); print('✓ Gemini OK')"
```

---

## 🧹 Maintenance

### Nettoyer et Reconstruire l'Index
```bash
# Supprimer l'index actuel
rm -f data/embeddings/faiss_index.bin

# Reconstruire
python main.py --step index
```

### Retraiter Tous les Documents
```bash
# Supprimer les documents processed
rm -f data/processed/*.json

# Retraiter
python main.py --step process
python main.py --step graph
python main.py --step index
```

### Réinitialisation Complète
```bash
# ATTENTION: Cela supprime TOUT (sauf raw)
rm -rf data/processed/*
rm -rf data/embeddings/*
rm -rf data/graphs/*

# Reconstruire tout
python main.py --full
```

---

## 📊 Workflow Complet Recommandé

### Pour la Première Utilisation
```bash
# 1. Vérifier le statut
python main.py --status

# 2. Traiter les documents (si nécessaire)
python main.py --step process
python main.py --step graph
python main.py --step index

# 3. Test rapide
python tests/test_gemini.py

# 4. Si OK, test approfondi
python tests/test_gemini_comprehensive.py

# 5. Utiliser le système
python main.py --step chatbot
```

**Temps total**: ~15 minutes

---

### Pour Ajouter des Documents
```bash
# 1. Télécharger nouveaux documents
python scripts/build_rich_database.py

# 2. Traiter les nouveaux documents
python main.py --step process

# 3. Reconstruire le graphe et l'index
python main.py --step graph
python main.py --step index

# 4. Tester
python tests/test_gemini.py
```

**Temps total**: ~30 minutes

---

### Pour Tests Quotidiens/Développement
```bash
# Test rapide après modifications
python tests/test_gemini.py

# Test spécifique avec une question
python -c "
from graph_rag import GraphRAGSystem
rag = GraphRAGSystem()
rag.load_faiss_index()
result = rag.answer_question('Votre question ici')
print(result['answer'])
"
```

---

## 🎯 Commandes par Cas d'Usage

### Cas 1: Je veux juste tester le système
```bash
python tests/test_gemini.py
```

### Cas 2: Je veux télécharger plus de documents
```bash
python scripts/build_rich_database.py
python main.py --step process
python main.py --step graph
python main.py --step index
```

### Cas 3: Le système ne répond pas correctement
```bash
# Reconstruire l'index
rm -f data/embeddings/faiss_index.bin
python main.py --step index
python tests/test_gemini.py
```

### Cas 4: Je veux tester toutes les questions
```bash
python tests/test_all_questions.py
# Choisir option 1 (rapide) ou 2 (moyen)
```

### Cas 5: Je veux utiliser le chatbot
```bash
python main.py --step chatbot
```

### Cas 6: Je veux intégrer dans mon code
```python
from graph_rag import GraphRAGSystem
rag = GraphRAGSystem()
rag.load_faiss_index()
result = rag.answer_question("Ma question")
print(result['answer'])
```

---

## 📞 Aide et Documentation

### Documentation Disponible
- `README.md` - Vue d'ensemble du projet
- `docs/READY_TO_RUN.md` - Guide de démarrage rapide
- `docs/TESTING_GUIDE.md` - Guide complet de test
- `docs/TEST_QUESTIONS.md` - 185 questions disponibles
- `docs/GUIDE_DOCUMENTS.txt` - Télécharger plus de documents

### Structure du Projet
```
Graph/
├── README.md                 # Documentation principale
├── COMMANDS.md              # Ce fichier - Toutes les commandes
├── requirements.txt         # Dépendances Python
├── config.py                # Configuration (Gemini API)
│
├── docs/                    # Documentation
│   ├── READY_TO_RUN.md
│   ├── TESTING_GUIDE.md
│   ├── TEST_QUESTIONS.md
│   └── GUIDE_*.md/txt
│
├── scripts/                 # Scripts utilitaires
│   ├── build_rich_database.py
│   └── download_*.py
│
├── tests/                   # Tests
│   ├── test_gemini.py
│   ├── test_gemini_comprehensive.py
│   └── test_all_questions.py
│
├── data/                    # Données
│   ├── raw/                # Documents EUR-Lex (64 fichiers)
│   ├── processed/          # Documents traités
│   ├── embeddings/         # Index FAISS
│   └── graphs/             # Graphe de connaissances
│
└── Core files              # Fichiers Python principaux
    ├── graph_rag.py        # Système RAG
    ├── main.py             # Pipeline principal
    ├── eurlex_fetcher_real.py
    └── ...
```

---

## ✅ Checklist de Démarrage

- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Configuration Gemini vérifiée (`config.py`)
- [ ] Statut des données vérifié (`python main.py --status`)
- [ ] Documents traités (`python main.py --step process`)
- [ ] Index FAISS construit (`python main.py --step index`)
- [ ] Test rapide réussi (`python tests/test_gemini.py`)
- [ ] Test approfondi réussi (`python tests/test_gemini_comprehensive.py`)
- [ ] Système prêt à utiliser! 🎉

---

## 🎉 Vous êtes prêt!

Exécutez votre premier test:
```bash
python tests/test_gemini.py
```

Pour toute question, consultez la documentation dans le dossier `docs/`.
