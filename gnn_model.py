"""
Graph Neural Network (GNN) Module
Implements GTN (Graph Transformer Network) for document representation learning
Uses PyTorch Geometric for efficient graph operations
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATConv, GCNConv, SAGEConv
from torch_geometric.data import Data
import numpy as np
from loguru import logger

from config import GNN_CONFIG


class GraphAttentionNetwork(nn.Module):
    """
    Graph Attention Network (GAT) for legal document analysis
    Learns document representations using graph structure and attention
    """

    def __init__(
        self,
        in_channels: int = 768,
        hidden_channels: int = 256,
        out_channels: int = 768,
        num_layers: int = 3,
        heads: int = 4,
        dropout: float = 0.1
    ):
        """
        Initialize GAT model

        Args:
            in_channels: Input feature dimension (embedding dimension)
            hidden_channels: Hidden layer dimension
            out_channels: Output dimension
            num_layers: Number of GAT layers
            heads: Number of attention heads
            dropout: Dropout probability
        """
        super(GraphAttentionNetwork, self).__init__()

        self.num_layers = num_layers
        self.dropout = dropout

        # Input layer
        self.convs = nn.ModuleList()
        self.convs.append(
            GATConv(in_channels, hidden_channels, heads=heads, dropout=dropout)
        )

        # Hidden layers
        for _ in range(num_layers - 2):
            self.convs.append(
                GATConv(
                    hidden_channels * heads,
                    hidden_channels,
                    heads=heads,
                    dropout=dropout
                )
            )

        # Output layer
        self.convs.append(
            GATConv(
                hidden_channels * heads,
                out_channels,
                heads=1,
                concat=False,
                dropout=dropout
            )
        )

        # Layer normalization
        self.norms = nn.ModuleList()
        for _ in range(num_layers - 1):
            self.norms.append(nn.LayerNorm(hidden_channels * heads))

        logger.info(f"GAT initialized: {num_layers} layers, {heads} heads")

    def forward(self, x, edge_index, edge_weight=None):
        """
        Forward pass

        Args:
            x: Node features [num_nodes, in_channels]
            edge_index: Graph edges [2, num_edges]
            edge_weight: Edge weights [num_edges] (optional)

        Returns:
            Node embeddings [num_nodes, out_channels]
        """
        for i, conv in enumerate(self.convs[:-1]):
            x = conv(x, edge_index)
            x = self.norms[i](x)
            x = F.elu(x)
            x = F.dropout(x, p=self.dropout, training=self.training)

        # Output layer
        x = self.convs[-1](x, edge_index)

        return x


class GraphSAGENetwork(nn.Module):
    """
    GraphSAGE for inductive learning on legal document graphs
    Better for large-scale graphs and new documents
    """

    def __init__(
        self,
        in_channels: int = 768,
        hidden_channels: int = 256,
        out_channels: int = 768,
        num_layers: int = 3,
        dropout: float = 0.1
    ):
        super(GraphSAGENetwork, self).__init__()

        self.num_layers = num_layers
        self.dropout = dropout

        self.convs = nn.ModuleList()
        self.convs.append(SAGEConv(in_channels, hidden_channels))

        for _ in range(num_layers - 2):
            self.convs.append(SAGEConv(hidden_channels, hidden_channels))

        self.convs.append(SAGEConv(hidden_channels, out_channels))

        self.norms = nn.ModuleList()
        for _ in range(num_layers - 1):
            self.norms.append(nn.LayerNorm(hidden_channels))

        logger.info(f"GraphSAGE initialized: {num_layers} layers")

    def forward(self, x, edge_index):
        for i, conv in enumerate(self.convs[:-1]):
            x = conv(x, edge_index)
            x = self.norms[i](x)
            x = F.relu(x)
            x = F.dropout(x, p=self.dropout, training=self.training)

        x = self.convs[-1](x, edge_index)
        return x


class LegalDocumentGNN:
    """
    Wrapper class for GNN operations on legal document graph
    """

    def __init__(self, model_type: str = "GAT"):
        """
        Initialize GNN

        Args:
            model_type: Type of GNN model (GAT or GraphSAGE)
        """
        self.model_type = model_type
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # Initialize model
        if model_type == "GAT":
            self.model = GraphAttentionNetwork(
                in_channels=GNN_CONFIG["hidden_channels"],
                hidden_channels=GNN_CONFIG["hidden_channels"],
                out_channels=GNN_CONFIG["hidden_channels"],
                num_layers=GNN_CONFIG["num_layers"],
                heads=GNN_CONFIG["heads"],
                dropout=GNN_CONFIG["dropout"]
            )
        else:
            self.model = GraphSAGENetwork(
                in_channels=GNN_CONFIG["hidden_channels"],
                hidden_channels=GNN_CONFIG["hidden_channels"],
                out_channels=GNN_CONFIG["hidden_channels"],
                num_layers=GNN_CONFIG["num_layers"],
                dropout=GNN_CONFIG["dropout"]
            )

        self.model.to(self.device)

        logger.info(f"GNN initialized on {self.device}")

    def networkx_to_pyg(self, nx_graph, node_embeddings: np.ndarray):
        """
        Convert NetworkX graph to PyTorch Geometric Data object

        Args:
            nx_graph: NetworkX graph
            node_embeddings: Node feature matrix [num_nodes, feature_dim]

        Returns:
            PyG Data object
        """
        # Get document nodes only (integers)
        doc_nodes = sorted([n for n in nx_graph.nodes() if isinstance(n, int)])

        # Create node feature matrix
        x = torch.FloatTensor(node_embeddings).to(self.device)

        # Create edge index
        edge_list = []
        edge_weights = []

        for u, v, data in nx_graph.edges(data=True):
            if isinstance(u, int) and isinstance(v, int):
                edge_list.append([u, v])
                edge_weights.append(data.get("weight", 1.0))

        if not edge_list:
            logger.warning("No edges found in graph!")
            edge_index = torch.zeros((2, 0), dtype=torch.long).to(self.device)
            edge_weight = torch.zeros(0).to(self.device)
        else:
            edge_index = torch.LongTensor(edge_list).t().contiguous().to(self.device)
            edge_weight = torch.FloatTensor(edge_weights).to(self.device)

        # Create PyG Data object
        data = Data(x=x, edge_index=edge_index, edge_attr=edge_weight)

        return data

    def encode_graph(self, pyg_data):
        """
        Encode graph using GNN

        Args:
            pyg_data: PyTorch Geometric Data object

        Returns:
            Node embeddings [num_nodes, hidden_dim]
        """
        self.model.eval()

        with torch.no_grad():
            embeddings = self.model(pyg_data.x, pyg_data.edge_index)

        return embeddings.cpu().numpy()

    def train_model(self, pyg_data, epochs: int = None):
        """
        Train GNN model (unsupervised with link prediction)

        Args:
            pyg_data: PyTorch Geometric Data object
            epochs: Number of training epochs

        Returns:
            Trained embeddings
        """
        epochs = epochs or GNN_CONFIG["epochs"]
        lr = GNN_CONFIG["learning_rate"]

        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)

        self.model.train()

        logger.info(f"Training GNN for {epochs} epochs...")

        for epoch in range(epochs):
            optimizer.zero_grad()

            # Forward pass
            embeddings = self.model(pyg_data.x, pyg_data.edge_index)

            # Simple reconstruction loss (predict edges)
            # Positive edges
            pos_edge_index = pyg_data.edge_index
            pos_scores = (embeddings[pos_edge_index[0]] * embeddings[pos_edge_index[1]]).sum(dim=1)

            # Negative sampling
            num_neg = pos_edge_index.size(1)
            neg_edge_index = torch.randint(0, embeddings.size(0), (2, num_neg), device=self.device)
            neg_scores = (embeddings[neg_edge_index[0]] * embeddings[neg_edge_index[1]]).sum(dim=1)

            # Binary cross entropy loss
            pos_loss = F.binary_cross_entropy_with_logits(pos_scores, torch.ones_like(pos_scores))
            neg_loss = F.binary_cross_entropy_with_logits(neg_scores, torch.zeros_like(neg_scores))

            loss = pos_loss + neg_loss

            loss.backward()
            optimizer.step()

            if (epoch + 1) % 10 == 0:
                logger.info(f"Epoch {epoch+1}/{epochs}, Loss: {loss.item():.4f}")

        logger.success("✓ GNN training complete")

        # Return final embeddings
        self.model.eval()
        with torch.no_grad():
            final_embeddings = self.model(pyg_data.x, pyg_data.edge_index)

        return final_embeddings.cpu().numpy()


def main():
    """Test GNN model"""
    import sys
    from loguru import logger

    logger.remove()
    logger.add(sys.stdout, level="INFO")

    # Create dummy data for testing
    num_nodes = 100
    num_edges = 500
    feature_dim = 768

    x = torch.randn(num_nodes, feature_dim)
    edge_index = torch.randint(0, num_nodes, (2, num_edges))

    data = Data(x=x, edge_index=edge_index)

    # Test GAT
    gnn = LegalDocumentGNN(model_type="GAT")
    embeddings = gnn.train_model(data, epochs=50)

    logger.success(f"✓ GNN test complete: {embeddings.shape}")


if __name__ == "__main__":
    main()
