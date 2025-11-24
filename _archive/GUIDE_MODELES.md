# Guide des Modèles IA pour le Chatbot Juridique

## 📊 Comparaison des Modèles

| Modèle | Taille | Français | Juridique | Vitesse | Recommandation |
|--------|--------|----------|-----------|---------|----------------|
| **Phi-3-mini-4k** ✅ | 3.8B | ⭐⭐⭐ | ⭐⭐⭐ | ⚡⚡⚡ | **Actuellement utilisé** |
| **Mistral-7B-Instruct-v0.3** 🏆 | 7B | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⚡⚡ | **Si Phi-3 insuffisant** |
| FLAN-T5-large ❌ | 780M | ⭐ | ⭐⭐ | ⚡⚡⚡ | **Obsolète - Retiré** |

---

## 🚀 Modèle Actuel : Phi-3-mini-4k-instruct

### ✅ Avantages
- **Rapide**: 3.8B paramètres, inférence rapide
- **Efficace**: Bon équilibre performance/ressources
- **Multilingual**: Supporte le français correctement
- **Déjà téléchargé**: Prêt à l'emploi

### ⚠️ Limitations possibles
- Moins optimisé pour le français que Mistral
- Contexte limité à 4k tokens
- Peut nécessiter des prompts très précis

### 🧪 Comment tester
```bash
python test_phi3_french.py
```

**Critères de réussite** :
- ✅ Taux de réussite ≥ 80% (4/5 tests)
- ✅ Correspondance mots-clés ≥ 50%
- ✅ Réponses en français cohérentes

---

## 🔄 Passer à Mistral-7B-Instruct (Si nécessaire)

### Quand basculer vers Mistral ?
- ❌ Phi-3 obtient < 60% de réussite aux tests
- ❌ Réponses en français de mauvaise qualité
- ❌ Manque de précision juridique
- ✅ Vous avez une GPU avec ≥8GB VRAM (ou acceptez CPU lent)

### Étape 1 : Télécharger Mistral
```bash
python download_mistral_backup.py
```
⏳ Durée : 10-20 minutes (14 GB)

### Étape 2 : Modifier `graph_rag.py`

**Dans la méthode `generator_pipeline` (ligne ~74), remplacez :**

```python
# AVANT (Phi-3)
model_name = "microsoft/Phi-3-mini-4k-instruct"

tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    trust_remote_code=True,
    torch_dtype=torch.float16 if device == 0 else torch.float32,
    device_map="auto"
)
```

**PAR (Mistral) :**

```python
# APRÈS (Mistral)
model_name = "mistralai/Mistral-7B-Instruct-v0.3"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16 if device == 0 else torch.float32,
    device_map="auto",
    low_cpu_mem_usage=True
)
```

### Étape 3 : Adapter les prompts pour Mistral

**Dans la méthode `generate_answer_professional` (ligne ~543), remplacez les prompts Phi-3 par le format Mistral :**

```python
# Format Mistral (plus simple)
prompt = f"""[INST] Vous êtes un expert juridique spécialisé en droit européen.

Contexte juridique:
{context_limited}

Question: {query}

Fournissez une réponse détaillée en français avec les références aux articles. [/INST]"""
```

### Étape 4 : Retester
```bash
python test_phi3_french.py
```
(Le script fonctionne aussi avec Mistral)

---

## 🎯 Format des Prompts par Modèle

### Phi-3 (Actuel)
```python
prompt = """<|system|>
Vous êtes un expert juridique...<|end|>
<|user|>
Question: {query}
Contexte: {context}<|end|>
<|assistant|>"""
```

### Mistral (Backup)
```python
prompt = """[INST] Vous êtes un expert juridique...
Question: {query}
Contexte: {context} [/INST]"""
```

---

## 📈 Résultats Attendus

### Avec Phi-3-mini (≥60% suffisant)
- ✅ Réponses en français grammaticalement correctes
- ✅ Citations d'articles RGPD
- ✅ Temps de réponse : 2-5 secondes

### Avec Mistral-7B (≥80% optimal)
- ✅✅ Réponses en français fluide et naturel
- ✅✅ Raisonnement juridique approfondi
- ⚠️ Temps de réponse : 5-15 secondes (plus lent)

---

## 🔧 Dépannage

### Erreur "Out of Memory" (OOM)
```python
# Réduire la précision (dans generator_pipeline)
torch_dtype=torch.float32  # Au lieu de float16
```

### Réponses trop courtes
```python
# Augmenter (dans generate_answer_professional)
max_new_tokens=1024  # Au lieu de 512
```

### Réponses hors sujet
```python
# Réduire température (dans generate_answer_professional)
temperature=0.05  # Au lieu de 0.1
```

---

## 💡 Recommandations Finales

### ✅ Commencez avec Phi-3
1. Testez avec `python test_phi3_french.py`
2. Si ≥60% de réussite → **Gardez Phi-3** (rapide et suffisant)
3. Si <60% de réussite → **Passez à Mistral**

### 🏆 Mistral = Meilleur choix si
- Vous avez une bonne GPU (≥8GB VRAM)
- Qualité > Vitesse
- Budget serveur permet inférence plus lente

### ⚡ Phi-3 = Meilleur choix si
- CPU/GPU limité
- Besoin de réponses rapides
- Volume élevé de requêtes

---

## 📞 Support
Si aucun des deux modèles ne donne satisfaction :
- Envisager **Mixtral-8x7B** (expert en français, mais nécessite 47GB)
- Ou utiliser une **API Claude/GPT** pour l'inférence (coût par requête)
