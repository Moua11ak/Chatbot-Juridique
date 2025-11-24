"""
Configuration for Legal Document Classification and Graph-RAG System
Pure Python - No external databases required
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
CACHE_DIR = PROJECT_ROOT / "cache"

# Create directories
for dir_path in [DATA_DIR, MODELS_DIR, CACHE_DIR]:
    dir_path.mkdir(exist_ok=True)

# API Configuration
API_CONFIG = {
    "gemini_api_key": "AIzaSyDXux2ueGIJgBR7_sbS6-Vtr7u5sI2TSUU",
    "use_gemini": True,  # Set to False to use local models (Phi-3/Mistral)
}

# Model Configuration
MODEL_CONFIG = {
    "local_model": "phi3",  # Options: "phi3" or "mistral"
    "phi3_model_name": "microsoft/Phi-3-mini-4k-instruct",
    "mistral_model_name": "mistralai/Mistral-7B-Instruct-v0.3",
}

# EUR-Lex Configuration
EURLEX_CONFIG = {
    "sparql_endpoint": "http://publications.europa.eu/webapi/rdf/sparql",
    "base_url": "https://eur-lex.europa.eu",
    "max_documents": 500,
    "timeout": 30,
    "languages": ["ENG"],  # English
}

# NLP Configuration
NLP_CONFIG = {
    "embedding_model": "nlpaueb/legal-bert-base-uncased",
    "max_sequence_length": 512,
    "batch_size": 16,
    "embedding_dim": 768,
}

# Classification Configuration
CLASSIFICATION_CONFIG = {
    "categories": [
        "data_protection",
        "competition",
        "consumer_protection",
        "digital_services",
        "intellectual_property",
        "tax_law",
        "environmental_law",
        "employment_law",
        "general"
    ],
    "min_confidence": 0.3,
}

# Graph Configuration
GRAPH_CONFIG = {
    "similarity_threshold": 0.7,  # Cosine similarity for creating edges
    "max_neighbors": 10,  # Maximum number of similar documents to connect
    "citation_weight": 2.0,  # Weight for citation edges
    "similarity_weight": 1.0,  # Weight for similarity edges
}

# GNN Configuration
GNN_CONFIG = {
    "hidden_channels": 256,
    "num_layers": 3,
    "dropout": 0.1,
    "heads": 4,  # For GAT (Graph Attention Network)
    "learning_rate": 0.001,
    "epochs": 100,
}

# RAG Configuration
RAG_CONFIG = {
    "top_k": 5,  # Number of documents to retrieve
    "context_window": 1000,  # Characters of context per document
    "min_similarity": 0.5,  # Minimum similarity for retrieval
    "use_graph_expansion": True,  # Expand context using graph neighbors
    "max_hops": 2,  # Maximum graph traversal hops
}

# FAISS Configuration
FAISS_CONFIG = {
    "index_type": "Flat",  # Options: Flat, IVF, HNSW
    "metric": "cosine",  # cosine or l2
    "nlist": 100,  # For IVF index
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    "log_file": PROJECT_ROOT / "logs" / "app.log",
}

# Chatbot Configuration
CHATBOT_CONFIG = {
    "welcome_message": "Bienvenue sur l'Assistant Juridique! Posez-moi des questions sur les réglementations européennes.",
    "max_history": 10,  # Number of conversation turns to remember
    "temperature": 0.1,  # For text generation (low for legal precision)
}
