"""
Document Chunking Module
Splits large documents into semantic chunks for better FAISS retrieval
"""

import pickle
import re
from typing import List, Dict
from loguru import logger


def split_into_chunks(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks based on sentences

    Args:
        text: Full document text
        chunk_size: Target chunk size in words
        overlap: Overlap between chunks in words

    Returns:
        List of text chunks
    """
    # Split into sentences (simple approach)
    sentences = re.split(r'(?<=[.!?])\s+', text)

    chunks = []
    current_chunk = []
    current_words = 0

    for sentence in sentences:
        words_in_sentence = len(sentence.split())

        if current_words + words_in_sentence > chunk_size and current_chunk:
            # Create chunk
            chunks.append(' '.join(current_chunk))

            # Keep last few sentences for overlap
            overlap_sentences = []
            overlap_words = 0
            for s in reversed(current_chunk):
                overlap_words += len(s.split())
                if overlap_words >= overlap:
                    break
                overlap_sentences.insert(0, s)

            current_chunk = overlap_sentences
            current_words = overlap_words

        current_chunk.append(sentence)
        current_words += words_in_sentence

    # Add last chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))

    return chunks


def chunk_large_documents(docs: List[Dict], size_threshold: int = 100000) -> List[Dict]:
    """
    Chunk documents that are too large

    Args:
        docs: List of document dictionaries
        size_threshold: Documents larger than this (chars) will be chunked

    Returns:
        List of documents (with chunks for large docs)
    """
    chunked_docs = []

    for doc in docs:
        text = doc.get('text', '')
        text_len = len(text)

        if text_len > size_threshold:
            # Large document - create chunks
            logger.info(f"Chunking {doc['celex']} ({text_len:,} chars)")

            chunks = split_into_chunks(text, chunk_size=1000, overlap=200)
            logger.info(f"  → Created {len(chunks)} chunks")

            # Create a document for each chunk
            for i, chunk in enumerate(chunks):
                chunk_doc = doc.copy()
                chunk_doc['text'] = chunk
                chunk_doc['chunk_id'] = i
                chunk_doc['total_chunks'] = len(chunks)
                chunk_doc['is_chunk'] = True
                chunk_doc['original_celex'] = doc['celex']

                # Add chunk number to title for clarity
                chunk_doc['title'] = f"{doc['title']} [Chunk {i+1}/{len(chunks)}]"

                chunked_docs.append(chunk_doc)
        else:
            # Small document - keep as-is
            doc['is_chunk'] = False
            chunked_docs.append(doc)

    return chunked_docs


def main():
    """Chunk large documents in the index"""
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("\n" + "="*70)
    print("DOCUMENT CHUNKING - Amélioration de l'index FAISS")
    print("="*70)

    # Load original documents
    docs_path = "data/embeddings/documents.pkl"
    print(f"\n📥 Chargement de {docs_path}...")

    with open(docs_path, 'rb') as f:
        original_docs = pickle.load(f)

    print(f"✅ {len(original_docs)} documents chargés")

    # Show documents that will be chunked
    print("\n📊 Analyse des documents volumineux:")
    large_docs = []
    for doc in original_docs:
        text_len = len(doc.get('text', ''))
        if text_len > 100000:
            large_docs.append((doc['celex'], text_len))
            print(f"  • {doc['celex']}: {text_len:,} chars → Sera découpé")

    if not large_docs:
        print("  Aucun document volumineux trouvé")
        return

    # Chunk documents
    print(f"\n⚙️  Découpage de {len(large_docs)} documents volumineux...")
    chunked_docs = chunk_large_documents(original_docs, size_threshold=100000)

    print(f"\n✅ Index étendu:")
    print(f"  Documents originaux: {len(original_docs)}")
    print(f"  Documents après chunking: {len(chunked_docs)}")
    print(f"  Chunks créés: {len(chunked_docs) - len(original_docs)}")

    # Save chunked documents
    output_path = "data/embeddings/documents_chunked.pkl"
    print(f"\n💾 Sauvegarde dans {output_path}...")

    with open(output_path, 'wb') as f:
        pickle.dump(chunked_docs, f)

    print("✅ Fichier sauvegardé!")

    # Show example chunks for RGPD
    print("\n📝 Exemple - Chunks du RGPD:")
    rgpd_chunks = [d for d in chunked_docs if d.get('original_celex') == '32016R0679' or d.get('celex') == '32016R0679']

    for i, chunk in enumerate(rgpd_chunks[:3]):
        print(f"\n  Chunk {i+1}:")
        print(f"    Taille: {len(chunk['text'])} chars")
        print(f"    Preview: {chunk['text'][:200]}...")

    print("\n" + "="*70)
    print("✅ CHUNKING TERMINÉ!")
    print("Prochaine étape: Reconstruire l'index FAISS avec ces chunks")
    print("Commande: python main.py --step build_graph")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
