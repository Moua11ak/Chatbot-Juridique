# Setup Guide - Legal Document Classification & Graph-RAG System

## Prerequisites

- **Python 3.8 or higher**
- **4GB+ RAM** (8GB+ recommended)
- **10GB+ free disk space**
- **Internet connection** (for downloading models and documents)
- **Optional**: NVIDIA GPU with CUDA for faster processing

## Installation Steps

### 1. Create Virtual Environment (Recommended)

#### Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux/Mac:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**Note**: If you have a CUDA-enabled GPU, install PyTorch with CUDA:

```bash
# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. Install PyTorch Geometric

PyTorch Geometric requires special installation:

```bash
# Find your PyTorch version
python -c "import torch; print(torch.__version__)"

# Install PyG (example for PyTorch 2.1.0 + CPU)
pip install torch-geometric
pip install pyg-lib torch-scatter torch-sparse -f https://data.pyg.org/whl/torch-2.1.0+cpu.html

# For CUDA 11.8
pip install pyg-lib torch-scatter torch-sparse -f https://data.pyg.org/whl/torch-2.1.0+cu118.html
```

### 4. Verify Installation

```bash
python -c "import torch; import transformers; import networkx; import faiss; print('✓ All core libraries installed successfully!')"
```

## Quick Start - Complete Pipeline

### Option 1: Run Everything at Once

```bash
# Run complete pipeline with 100 documents (fastest for testing)
python main.py --full --max-docs 100
```

This will:
1. ✅ Fetch 100 EUR-Lex documents
2. ✅ Process them with Legal-BERT
3. ✅ Build knowledge graph
4. ✅ Create FAISS index
5. ✅ Launch interactive chatbot

**Estimated time**: 30-60 minutes (depends on internet speed and CPU/GPU)

### Option 2: Step-by-Step Execution

More control over each step:

```bash
# Step 1: Fetch documents (5-10 minutes for 100 docs)
python main.py --step fetch --max-docs 100

# Step 2: Process with NLP (10-20 minutes)
python main.py --step process

# Step 3: Build graph (1-2 minutes)
python main.py --step graph

# Step 4: Build RAG index (1-2 minutes)
python main.py --step index

# Step 5: Run chatbot
python main.py --step chatbot
```

## Using the Chatbot

Once the chatbot is running:

```
You: help
```

Shows all available commands:
- `help` - Display help menu
- `examples` - Show example questions
- `history` - View conversation history
- `stats` - Show system statistics
- `quit` - Exit chatbot

### Example Questions

```
You: What are the GDPR requirements for data processing?

You: How is personal data defined?

You: What are the obligations of data controllers?

You: What regulations govern digital services?
```

## Troubleshooting

### Issue: PyTorch Geometric Installation Fails

**Solution**:
```bash
# Install from conda (easier)
conda install pyg -c pyg

# Or build from source
pip install git+https://github.com/pyg-team/pytorch_geometric.git
```

### Issue: FAISS Installation Fails on Windows

**Solution**:
```bash
# Use conda instead
conda install -c conda-forge faiss-cpu

# Or use pre-built wheel
pip install faiss-cpu --no-cache-dir
```

### Issue: Out of Memory During Processing

**Solution**:
1. Reduce batch size in `config.py`:
```python
NLP_CONFIG = {
    "batch_size": 8,  # Reduce from 16 to 8
}
```

2. Process fewer documents:
```bash
python main.py --step fetch --max-docs 50
```

### Issue: EUR-Lex API Timeout

**Solution**:
The system automatically falls back to sample documents. If you want to increase timeout:

Edit `config.py`:
```python
EURLEX_CONFIG = {
    "timeout": 60,  # Increase from 30 to 60 seconds
}
```

### Issue: CUDA Out of Memory

**Solution**:
1. Use CPU instead (slower but works):
```python
# In nlp_processor.py or gnn_model.py
device = torch.device("cpu")  # Force CPU
```

2. Or reduce model complexity in `config.py`:
```python
GNN_CONFIG = {
    "hidden_channels": 128,  # Reduce from 256
    "num_layers": 2,  # Reduce from 3
}
```

## Performance Optimization

### For Faster Processing:

1. **Use GPU**: Install CUDA-enabled PyTorch
2. **Increase Batch Size**: If you have enough RAM
3. **Use Fewer Documents**: Start with 100, then scale up
4. **Enable Mixed Precision**: For newer GPUs

### For Lower Memory Usage:

1. **Reduce Batch Size**: In `config.py`
2. **Process in Chunks**: Run each step separately
3. **Use Smaller Model**: Consider using a smaller BERT variant

## Data Management

### Check Current Status

```bash
python main.py --status
```

Shows:
- Number of raw documents
- Number of processed documents
- Graph status
- RAG index status

### Clear and Restart

```bash
# Delete all data and start fresh
rm -rf data/*
python main.py --full --max-docs 100
```

### Backup Your Data

```bash
# Create backup
tar -czf legal_graph_backup.tar.gz data/

# Restore backup
tar -xzf legal_graph_backup.tar.gz
```

## Advanced Configuration

### 1. Customize Document Categories

Edit `config.py`:

```python
CLASSIFICATION_CONFIG = {
    "categories": [
        "data_protection",
        "competition",
        "consumer_protection",
        "your_custom_category",  # Add custom categories
    ],
}
```

### 2. Adjust Graph Parameters

```python
GRAPH_CONFIG = {
    "similarity_threshold": 0.7,  # Lower = more edges
    "max_neighbors": 10,  # Higher = denser graph
    "citation_weight": 2.0,
    "similarity_weight": 1.0,
}
```

### 3. Tune RAG Performance

```python
RAG_CONFIG = {
    "top_k": 5,  # More documents = better context but slower
    "min_similarity": 0.5,  # Lower = more results
    "max_hops": 2,  # Graph traversal depth
}
```

## Production Deployment

### 1. Run as a Service

Create a systemd service (Linux):

```ini
[Unit]
Description=Legal Document Chatbot
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/Graph
ExecStart=/path/to/venv/bin/python main.py --step chatbot
Restart=always

[Install]
WantedBy=multi-user.target
```

### 2. Docker Deployment (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py", "--step", "chatbot"]
```

### 3. API Wrapper (Future Enhancement)

Wrap chatbot in FastAPI for REST API:

```python
from fastapi import FastAPI
from chatbot import LegalDocumentChatbot

app = FastAPI()
chatbot = LegalDocumentChatbot()

@app.post("/ask")
def ask_question(question: str):
    response = chatbot.rag_system.answer_question(question)
    return response
```

## Testing

### Run Individual Module Tests

```bash
# Test document fetcher
python eurlex_fetcher.py

# Test NLP processor
python nlp_processor.py

# Test graph builder
python graph_builder.py

# Test GNN model
python gnn_model.py

# Test Graph-RAG
python graph_rag.py
```

### Verify Data Pipeline

```bash
# Check raw documents
ls -lh data/raw/*.json | head -5

# Check processed documents
ls -lh data/processed/*.json | head -5

# Check graph
python -c "from graph_builder import LegalKnowledgeGraph; g = LegalKnowledgeGraph(); g.load_graph(); print(f'Nodes: {g.graph.number_of_nodes()}, Edges: {g.graph.number_of_edges()}')"
```

## Next Steps

After successful setup:

1. **Test with Sample Queries**: Use the example questions
2. **Explore the Graph**: Analyze document relationships
3. **Customize Categories**: Add domain-specific categories
4. **Train GNN Model**: Enhance document representations
5. **Scale Up**: Process more documents (500-1000)
6. **Build API**: Create REST API for integration
7. **Add Visualization**: Create web dashboard

## Getting Help

### Logs

Check detailed logs:
```bash
# View pipeline log
tail -f logs/pipeline.log

# Run with verbose mode
python main.py --step chatbot --verbose
```

### Common Commands

```bash
# Check system status
python main.py --status

# Rebuild everything
python main.py --full --max-docs 100

# Just run chatbot
python main.py --step chatbot

# Process new documents
python main.py --step fetch --max-docs 50
python main.py --step process
python main.py --step graph
python main.py --step index
```

## System Requirements Summary

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.8 | 3.10+ |
| RAM | 4 GB | 8 GB+ |
| Disk Space | 5 GB | 10 GB+ |
| CPU | 2 cores | 4+ cores |
| GPU | None | NVIDIA with CUDA |
| Internet | Required for setup | Required for EUR-Lex access |

## Estimated Processing Times

| Task | 100 docs | 500 docs | 1000 docs |
|------|----------|----------|-----------|
| Fetch | 5 min | 20 min | 40 min |
| Process (CPU) | 15 min | 60 min | 120 min |
| Process (GPU) | 5 min | 20 min | 40 min |
| Build Graph | 1 min | 3 min | 5 min |
| Build Index | 1 min | 2 min | 4 min |
| **Total (CPU)** | **22 min** | **85 min** | **169 min** |
| **Total (GPU)** | **12 min** | **45 min** | **89 min** |

---

**Ready to start? Run:**
```bash
python main.py --full --max-docs 100
```

Good luck! 🚀
