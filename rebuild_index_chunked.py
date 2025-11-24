"""
Rebuild FAISS Index with Chunked Documents
Creates embeddings for all chunks and builds new index
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pickle
import numpy as np
import faiss
from tqdm import tqdm
from loguru import logger

from nlp_processor import LegalNLPProcessor


def main():
    print("\n" + "="*70)
    print("RECONSTRUCTION INDEX FAISS - Avec Documents Découpés")
    print("="*70)

    # Load chunked documents
    chunked_path = "data/embeddings/documents_chunked.pkl"
    print(f"\n📥 Chargement de {chunked_path}...")

    with open(chunked_path, 'rb') as f:
        documents = pickle.load(f)

    print(f"✅ {len(documents)} documents/chunks chargés")

    # Count chunks vs full docs
    chunks_count = sum(1 for d in documents if d.get('is_chunk', False))
    full_docs_count = len(documents) - chunks_count

    print(f"   • Documents complets: {full_docs_count}")
    print(f"   • Chunks de documents volumineux: {chunks_count}")

    # Initialize NLP processor
    print("\n⚙️  Initialisation du processeur NLP...")
    nlp = LegalNLPProcessor()
    print("✅ NLP Processor prêt")

    # Generate embeddings for all documents/chunks (BATCH MODE - FAST!)
    print(f"\n🔄 Génération de {len(documents)} embeddings en mode batch...")
    print("   (Utilisation du traitement parallèle pour accélérer...)")

    # Extract all texts
    texts = [doc.get('text', '') for doc in documents]

    # Use batch_generate_embeddings for speed
    embeddings_list = nlp.batch_generate_embeddings(texts)

    print(f"✅ {len(embeddings_list)} embeddings générés")

    # Convert to numpy array
    print("\n📊 Construction de l'index FAISS...")
    embeddings = np.array(embeddings_list).astype('float32')

    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings)

    # Create FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    print(f"✅ Index FAISS créé:")
    print(f"   • Dimension: {dimension}")
    print(f"   • Documents: {len(documents)}")

    # Save index and documents
    print("\n💾 Sauvegarde de l'index...")

    # Backup old index
    import shutil
    import os

    old_index = "data/embeddings/faiss_index.bin"
    old_docs = "data/embeddings/documents.pkl"

    if os.path.exists(old_index):
        shutil.copy(old_index, "data/embeddings/faiss_index_backup.bin")
        print("   • Ancienne index sauvegardée: faiss_index_backup.bin")

    if os.path.exists(old_docs):
        shutil.copy(old_docs, "data/embeddings/documents_backup.pkl")
        print("   • Anciens documents sauvegardés: documents_backup.pkl")

    # Save new index
    faiss.write_index(index, old_index)
    print(f"   • Nouvel index écrit: faiss_index.bin")

    with open(old_docs, 'wb') as f:
        pickle.dump(documents, f)
    print(f"   • Nouveaux documents écrits: documents.pkl")

    print("\n✅ Index reconstruit avec succès!")

    # Show some stats about RGPD chunks
    print("\n📊 Statistiques RGPD:")
    rgpd_chunks = [d for d in documents if d.get('original_celex') == '32016R0679' or d.get('celex') == '32016R0679']
    print(f"   • Nombre de chunks RGPD: {len(rgpd_chunks)}")

    if rgpd_chunks:
        avg_size = sum(len(d['text']) for d in rgpd_chunks) / len(rgpd_chunks)
        print(f"   • Taille moyenne par chunk: {avg_size:.0f} chars")

    print("\n" + "="*70)
    print("✅ PRÊT POUR LES TESTS!")
    print("Commande: python test_final_complet.py")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
