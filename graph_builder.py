"""
Graph Builder Module
Builds knowledge graph using NetworkX (no Neo4j required)
Implements GNN/GTN for graph neural network processing
"""

import json
import pickle
from pathlib import Path
from typing import List, Dict, Tuple, Set
import numpy as np
import networkx as nx
from sklearn.metrics.pairwise import cosine_similarity
from tqdm import tqdm
from loguru import logger

from config import GRAPH_CONFIG, DATA_DIR


class LegalKnowledgeGraph:
    """
    In-memory knowledge graph for legal documents
    Uses NetworkX for graph operations
    """

    def __init__(self):
        self.graph = nx.DiGraph()  # Directed graph for citations
        self.processed_dir = DATA_DIR / "processed"
        self.graph_dir = DATA_DIR / "graphs"
        self.graph_dir.mkdir(exist_ok=True, parents=True)

        self.similarity_threshold = GRAPH_CONFIG["similarity_threshold"]
        self.max_neighbors = GRAPH_CONFIG["max_neighbors"]
        self.citation_weight = GRAPH_CONFIG["citation_weight"]
        self.similarity_weight = GRAPH_CONFIG["similarity_weight"]

        # Document index for fast lookup
        self.doc_index = {}  # celex -> node_id
        self.embeddings = []  # List of embeddings
        self.celex_list = []  # List of celex numbers

        logger.info("Knowledge Graph initialized")

    def load_documents(self) -> int:
        """
        Load all processed documents into graph

        Returns:
            Number of documents loaded
        """
        logger.info("Loading documents into graph...")

        doc_files = list(self.processed_dir.glob("*.json"))

        if not doc_files:
            logger.error("No processed documents found!")
            return 0

        for idx, doc_path in enumerate(tqdm(doc_files, desc="Loading documents")):
            try:
                with open(doc_path, "r", encoding="utf-8") as f:
                    doc = json.load(f)

                celex = doc["celex"]
                node_id = idx

                # Add document node
                self.graph.add_node(
                    node_id,
                    celex=celex,
                    title=doc["title"],
                    date=doc.get("date", ""),
                    type=doc.get("type", ""),
                    primary_category=doc.get("primary_category", "general"),
                    categories=[cat["name"] for cat in doc.get("categories", [])],
                    word_count=doc.get("word_count", 0),
                    article_count=doc.get("article_count", 0),
                    key_terms=doc.get("key_terms", []),
                    text_summary=doc.get("text", "")[:500],  # First 500 chars
                )

                # Store for indexing
                self.doc_index[celex] = node_id
                self.embeddings.append(np.array(doc["embedding"]))
                self.celex_list.append(celex)

                # Add article nodes
                for article in doc.get("articles", []):
                    art_id = f"{celex}_art_{article['number']}"
                    art_node = f"art_{node_id}_{article['number']}"

                    self.graph.add_node(
                        art_node,
                        type="article",
                        article_number=article["number"],
                        text=article.get("text", "")[:200],
                        parent_doc=celex
                    )

                    # Link article to document
                    self.graph.add_edge(node_id, art_node, type="contains", weight=1.0)

            except Exception as e:
                logger.error(f"Error loading {doc_path.name}: {e}")

        self.embeddings = np.array(self.embeddings)
        logger.info(f"Loaded {len(self.doc_index)} documents into graph")

        return len(self.doc_index)

    def build_citation_edges(self):
        """
        Build edges based on document citations
        """
        logger.info("Building citation edges...")

        edge_count = 0

        for doc_path in tqdm(list(self.processed_dir.glob("*.json")), desc="Citations"):
            try:
                with open(doc_path, "r", encoding="utf-8") as f:
                    doc = json.load(f)

                source_celex = doc["celex"]
                if source_celex not in self.doc_index:
                    continue

                source_node = self.doc_index[source_celex]

                # Add citation edges
                for citation in doc.get("citations", []):
                    # Try to match citation
                    target_node = None

                    # Direct CELEX match
                    if citation in self.doc_index:
                        target_node = self.doc_index[citation]
                    else:
                        # Try to find partial matches
                        for celex in self.celex_list:
                            if citation in celex or celex in citation:
                                target_node = self.doc_index[celex]
                                break

                    if target_node is not None:
                        self.graph.add_edge(
                            source_node,
                            target_node,
                            type="cites",
                            weight=self.citation_weight
                        )
                        edge_count += 1

            except Exception as e:
                logger.error(f"Error processing citations: {e}")

        logger.info(f"Added {edge_count} citation edges")

    def build_similarity_edges(self):
        """
        Build edges based on embedding similarity
        """
        logger.info("Computing document similarities...")

        # Compute pairwise cosine similarities
        similarities = cosine_similarity(self.embeddings)

        edge_count = 0

        for i in tqdm(range(len(self.embeddings)), desc="Similarity edges"):
            # Get top-k most similar documents (excluding self)
            sim_scores = similarities[i]
            top_indices = np.argsort(sim_scores)[::-1][1:self.max_neighbors+1]

            for j in top_indices:
                sim_score = sim_scores[j]

                if sim_score >= self.similarity_threshold:
                    # Add bidirectional similarity edge
                    self.graph.add_edge(
                        i, j,
                        type="similar_to",
                        weight=self.similarity_weight,
                        similarity=float(sim_score)
                    )
                    edge_count += 1

        logger.info(f"Added {edge_count} similarity edges")

    def build_category_edges(self):
        """
        Build edges between documents in same category
        """
        logger.info("Building category edges...")

        # Group documents by category
        category_groups = {}

        for node_id in self.graph.nodes():
            node_data = self.graph.nodes[node_id]
            if "categories" in node_data:
                for category in node_data["categories"]:
                    if category not in category_groups:
                        category_groups[category] = []
                    category_groups[category].append(node_id)

        edge_count = 0

        # Connect documents in same category
        for category, nodes in category_groups.items():
            for i, node1 in enumerate(nodes):
                for node2 in nodes[i+1:]:
                    if not self.graph.has_edge(node1, node2):
                        self.graph.add_edge(
                            node1, node2,
                            type="same_category",
                            weight=0.5,
                            category=category
                        )
                        edge_count += 1

        logger.info(f"Added {edge_count} category edges")

    def compute_graph_metrics(self) -> Dict:
        """
        Compute graph statistics and metrics

        Returns:
            Dictionary of graph metrics
        """
        logger.info("Computing graph metrics...")

        # Basic metrics
        num_nodes = self.graph.number_of_nodes()
        num_edges = self.graph.number_of_edges()

        # Document nodes only (exclude articles)
        doc_nodes = [n for n in self.graph.nodes() if isinstance(n, int)]

        # Degree statistics
        degrees = [self.graph.degree(n) for n in doc_nodes]
        avg_degree = np.mean(degrees) if degrees else 0
        max_degree = np.max(degrees) if degrees else 0

        # Clustering coefficient
        try:
            clustering = nx.average_clustering(self.graph.to_undirected())
        except:
            clustering = 0

        # Connected components
        num_components = nx.number_weakly_connected_components(self.graph)

        metrics = {
            "num_nodes": num_nodes,
            "num_edges": num_edges,
            "num_documents": len(doc_nodes),
            "avg_degree": float(avg_degree),
            "max_degree": int(max_degree),
            "clustering_coefficient": float(clustering),
            "num_components": num_components,
        }

        return metrics

    def get_neighbors(self, celex: str, max_hops: int = 1) -> List[str]:
        """
        Get neighboring documents in the graph

        Args:
            celex: Document CELEX number
            max_hops: Maximum number of hops

        Returns:
            List of neighboring CELEX numbers
        """
        if celex not in self.doc_index:
            return []

        node_id = self.doc_index[celex]
        neighbors = set()

        # BFS traversal
        visited = {node_id}
        queue = [(node_id, 0)]

        while queue:
            current, hops = queue.pop(0)

            if hops < max_hops:
                for neighbor in self.graph.neighbors(current):
                    if neighbor not in visited and isinstance(neighbor, int):
                        visited.add(neighbor)
                        neighbors.add(neighbor)
                        queue.append((neighbor, hops + 1))

        # Convert node IDs to CELEX
        neighbor_celex = []
        for node_id in neighbors:
            celex = self.graph.nodes[node_id].get("celex")
            if celex:
                neighbor_celex.append(celex)

        return neighbor_celex

    def get_similar_documents(self, celex: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Get most similar documents based on graph edges

        Args:
            celex: Document CELEX number
            top_k: Number of similar documents to return

        Returns:
            List of (celex, similarity_score) tuples
        """
        if celex not in self.doc_index:
            return []

        node_id = self.doc_index[celex]
        similar = []

        for neighbor in self.graph.neighbors(node_id):
            if isinstance(neighbor, int):
                edge_data = self.graph.get_edge_data(node_id, neighbor)

                if edge_data and edge_data.get("type") == "similar_to":
                    neighbor_celex = self.graph.nodes[neighbor].get("celex")
                    similarity = edge_data.get("similarity", 0.0)

                    if neighbor_celex:
                        similar.append((neighbor_celex, similarity))

        # Sort by similarity
        similar.sort(key=lambda x: x[1], reverse=True)

        return similar[:top_k]

    def save_graph(self, filename: str = "legal_knowledge_graph.pkl"):
        """
        Save graph to disk

        Args:
            filename: Output filename
        """
        filepath = self.graph_dir / filename

        graph_data = {
            "graph": self.graph,
            "doc_index": self.doc_index,
            "embeddings": self.embeddings,
            "celex_list": self.celex_list,
        }

        with open(filepath, "wb") as f:
            pickle.dump(graph_data, f)

        logger.info(f"Graph saved to {filepath}")

    def load_graph(self, filename: str = "legal_knowledge_graph.pkl"):
        """
        Load graph from disk

        Args:
            filename: Input filename
        """
        filepath = self.graph_dir / filename

        if not filepath.exists():
            logger.error(f"Graph file not found: {filepath}")
            return False

        with open(filepath, "rb") as f:
            graph_data = pickle.load(f)

        self.graph = graph_data["graph"]
        self.doc_index = graph_data["doc_index"]
        self.embeddings = graph_data["embeddings"]
        self.celex_list = graph_data["celex_list"]

        logger.info(f"Graph loaded from {filepath}")
        return True

    def build_complete_graph(self):
        """
        Build complete knowledge graph with all edges
        """
        logger.info("Building complete knowledge graph...")

        # Load documents
        doc_count = self.load_documents()

        if doc_count == 0:
            logger.error("No documents loaded!")
            return

        # Build edges
        self.build_citation_edges()
        self.build_similarity_edges()
        self.build_category_edges()

        # Compute metrics
        metrics = self.compute_graph_metrics()

        logger.info("\n=== Graph Statistics ===")
        for key, value in metrics.items():
            logger.info(f"{key}: {value}")

        # Save graph
        self.save_graph()

        logger.success("✓ Knowledge graph built successfully")


def main():
    """Main execution"""
    import sys
    from loguru import logger

    logger.remove()
    logger.add(sys.stdout, level="INFO")

    graph = LegalKnowledgeGraph()
    graph.build_complete_graph()


if __name__ == "__main__":
    main()
