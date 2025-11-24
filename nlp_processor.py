"""
NLP Processing Module
Handles document classification, embedding generation, and entity extraction
Uses HuggingFace transformers with Legal-BERT
"""

import json
import pickle
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification, pipeline
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from loguru import logger

from config import NLP_CONFIG, CLASSIFICATION_CONFIG, DATA_DIR


class LegalNLPProcessor:
    """Professional NLP processor for legal documents"""

    def __init__(self):
        self.model_name = NLP_CONFIG["embedding_model"]
        self.max_length = NLP_CONFIG["max_sequence_length"]
        self.batch_size = NLP_CONFIG["batch_size"]
        self.embedding_dim = NLP_CONFIG["embedding_dim"]

        self.categories = CLASSIFICATION_CONFIG["categories"]

        self.raw_dir = DATA_DIR / "raw"
        self.processed_dir = DATA_DIR / "processed"
        self.processed_dir.mkdir(exist_ok=True, parents=True)

        logger.info("Initializing NLP models...")

        # Load Legal-BERT for embeddings
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModel.from_pretrained(self.model_name)
        self.model.eval()

        # Use sentence transformers for better embeddings
        try:
            self.sentence_model = SentenceTransformer(self.model_name)
            logger.info("Loaded SentenceTransformer model")
        except:
            self.sentence_model = None
            logger.warning("SentenceTransformer not available, using base model")

        # Check for GPU
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

        logger.info(f"NLP Processor initialized on {self.device}")

    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for text using Legal-BERT

        Args:
            text: Input text

        Returns:
            Embedding vector (768-dim)
        """
        if self.sentence_model:
            # Use sentence-transformers for better embeddings
            embedding = self.sentence_model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False
            )
            return embedding

        # Fallback: use base model with [CLS] token
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            max_length=self.max_length,
            truncation=True,
            padding=True
        )

        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use [CLS] token embedding
            embedding = outputs.last_hidden_state[:, 0, :].squeeze()

        return embedding.cpu().numpy()

    def batch_generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple texts efficiently

        Args:
            texts: List of input texts

        Returns:
            Array of embeddings (N x 768)
        """
        if self.sentence_model:
            embeddings = self.sentence_model.encode(
                texts,
                batch_size=self.batch_size,
                convert_to_numpy=True,
                show_progress_bar=True
            )
            return embeddings

        # Fallback: batch processing with base model
        all_embeddings = []

        for i in tqdm(range(0, len(texts), self.batch_size), desc="Generating embeddings"):
            batch = texts[i:i+self.batch_size]

            inputs = self.tokenizer(
                batch,
                return_tensors="pt",
                max_length=self.max_length,
                truncation=True,
                padding=True
            )

            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()

            all_embeddings.append(embeddings)

        return np.vstack(all_embeddings)

    def classify_document(self, text: str, title: str) -> List[Tuple[str, float]]:
        """
        Classify document into legal categories

        Args:
            text: Document text
            title: Document title

        Returns:
            List of (category, confidence) tuples
        """
        # Keyword-based classification (simple but effective)
        content = (title + " " + text[:2000]).lower()

        category_keywords = {
            "data_protection": [
                "data protection", "privacy", "gdpr", "personal data",
                "data subject", "data controller", "data processor"
            ],
            "competition": [
                "competition", "market", "antitrust", "monopoly",
                "merger", "dominant position", "cartel"
            ],
            "consumer_protection": [
                "consumer", "rights", "protection", "user rights",
                "consumer protection", "unfair practices"
            ],
            "digital_services": [
                "digital services", "online platform", "intermediary",
                "hosting", "content moderation", "illegal content"
            ],
            "intellectual_property": [
                "copyright", "patent", "trademark", "intellectual property",
                "design right", "geographical indication"
            ],
            "tax_law": [
                "tax", "vat", "taxation", "fiscal", "revenue",
                "tax authority", "customs"
            ],
            "environmental_law": [
                "environmental", "climate", "emission", "pollution",
                "waste", "sustainability", "green"
            ],
            "employment_law": [
                "employment", "worker", "employee", "labour",
                "working conditions", "social security"
            ],
        }

        results = []

        for category, keywords in category_keywords.items():
            # Count keyword matches
            matches = sum(1 for keyword in keywords if keyword in content)
            confidence = min(matches / 3.0, 1.0)  # Normalize to 0-1

            if confidence >= CLASSIFICATION_CONFIG["min_confidence"]:
                results.append((category, confidence))

        # Sort by confidence
        results.sort(key=lambda x: x[1], reverse=True)

        # Always include at least 'general' if no matches
        if not results:
            results = [("general", 1.0)]

        return results

    def extract_key_terms(self, text: str, top_n: int = 10) -> List[str]:
        """
        Extract key legal terms from text

        Args:
            text: Document text
            top_n: Number of terms to extract

        Returns:
            List of key terms
        """
        # Simple frequency-based extraction
        # In production, use TF-IDF or more sophisticated methods

        legal_terms = {
            "regulation", "directive", "decision", "recommendation",
            "article", "paragraph", "chapter", "section",
            "member state", "european union", "commission",
            "court of justice", "compliance", "obligation",
            "right", "duty", "requirement", "provision",
            "implementation", "enforcement", "penalty"
        }

        text_lower = text.lower()
        found_terms = []

        for term in legal_terms:
            if term in text_lower:
                count = text_lower.count(term)
                found_terms.append((term, count))

        found_terms.sort(key=lambda x: x[1], reverse=True)

        return [term for term, _ in found_terms[:top_n]]

    def process_document(self, doc_path: Path) -> Dict:
        """
        Process a single document: classify, embed, extract terms

        Args:
            doc_path: Path to document JSON file

        Returns:
            Processed document dictionary
        """
        with open(doc_path, "r", encoding="utf-8") as f:
            doc = json.load(f)

        text = doc.get("text", "")
        title = doc.get("title", "")

        if not text:
            logger.warning(f"Empty text for {doc.get('celex', 'unknown')}")
            return None

        # Generate embedding
        summary_text = f"{title} {' '.join(text.split()[:500])}"
        embedding = self.generate_embedding(summary_text)

        # Classify document
        categories = self.classify_document(text, title)

        # Extract key terms
        key_terms = self.extract_key_terms(text)

        # Generate article embeddings
        article_embeddings = []
        for article in doc.get("articles", []):
            art_text = article.get("text", "")
            if art_text:
                art_emb = self.generate_embedding(art_text[:500])
                article_embeddings.append({
                    "number": article["number"],
                    "embedding": art_emb.tolist()
                })

        # Prepare processed document
        processed = {
            "celex": doc["celex"],
            "title": title,
            "date": doc.get("date", ""),
            "type": doc.get("type", ""),
            "text": text,
            "articles": doc.get("articles", []),
            "citations": doc.get("citations", []),
            "word_count": doc.get("word_count", 0),
            "article_count": doc.get("article_count", 0),
            "embedding": embedding.tolist(),
            "categories": [{"name": cat, "confidence": conf} for cat, conf in categories],
            "primary_category": categories[0][0] if categories else "general",
            "key_terms": key_terms,
            "article_embeddings": article_embeddings,
        }

        return processed

    def process_all(self) -> int:
        """
        Process all raw documents

        Returns:
            Number of successfully processed documents
        """
        logger.info("Processing all documents...")

        raw_files = list(self.raw_dir.glob("*.json"))

        if not raw_files:
            logger.error("No raw documents found!")
            return 0

        success_count = 0

        for doc_path in tqdm(raw_files, desc="Processing documents"):
            try:
                processed = self.process_document(doc_path)

                if processed:
                    # Save processed document
                    output_path = self.processed_dir / doc_path.name
                    with open(output_path, "w", encoding="utf-8") as f:
                        json.dump(processed, f, ensure_ascii=False, indent=2)

                    success_count += 1

            except Exception as e:
                logger.error(f"Error processing {doc_path.name}: {e}")

        logger.info(f"Processing complete: {success_count}/{len(raw_files)} documents")
        return success_count


def main():
    """Main execution"""
    import sys
    from loguru import logger

    logger.remove()
    logger.add(sys.stdout, level="INFO")

    processor = LegalNLPProcessor()
    count = processor.process_all()

    logger.success(f"✓ Processed {count} documents successfully")


if __name__ == "__main__":
    main()
