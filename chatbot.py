"""
Legal Document Chatbot Interface
Interactive question-answering system using Graph-RAG
"""

import sys
from typing import List, Dict
from datetime import datetime
from loguru import logger

from config import CHATBOT_CONFIG
from graph_rag import GraphRAGSystem


class LegalDocumentChatbot:
    """
    Professional chatbot for legal document queries
    Uses Graph-RAG for intelligent question answering
    """

    def __init__(self):
        self.welcome_message = CHATBOT_CONFIG["welcome_message"]
        self.max_history = CHATBOT_CONFIG["max_history"]

        # Initialize Graph-RAG system
        logger.info("Initializing chatbot...")
        self.rag_system = GraphRAGSystem()

        # Ensure FAISS index is loaded
        if self.rag_system.index is None:
            logger.info("Loading FAISS index...")
            self.rag_system.load_faiss_index()

        # Conversation history
        self.history = []

        logger.success("✓ Chatbot ready!")

    def format_response(self, response: Dict) -> str:
        """
        Format RAG response for display

        Args:
            response: Response dictionary from Graph-RAG

        Returns:
            Formatted response string
        """
        output = []

        # Answer
        output.append(f"\n{'='*70}")
        output.append(f"Réponse (Confiance: {response['confidence']:.0%}):")
        output.append(f"{'='*70}")
        output.append(f"{response['answer']}\n")

        # Sources
        if response.get("sources"):
            output.append(f"📚 Sources ({len(response['sources'])} documents):")
            for i, source in enumerate(response['sources'][:5], 1):
                output.append(
                    f"  {i}. {source['title'][:60]}..."
                )
                output.append(
                    f"     Catégorie: {source['category']} | "
                    f"Pertinence: {source['relevance_score']:.0%}"
                )

        # Additional info
        if response.get("num_sources", 0) > 5:
            output.append(f"\n  ... et {response['num_sources'] - 5} documents supplémentaires\n")

        return "\n".join(output)

    def add_to_history(self, query: str, response: Dict):
        """
        Add interaction to conversation history

        Args:
            query: User query
            response: System response
        """
        self.history.append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "answer": response["answer"],
            "confidence": response["confidence"]
        })

        # Keep only recent history
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

    def get_suggestion_queries(self) -> List[str]:
        """
        Get suggested queries for user

        Returns:
            List of suggested queries
        """
        return [
            "Quelles sont les principales exigences du RGPD en matière de protection des données ?",
            "Comment sont définies les données personnelles dans les règlements EU ?",
            "Quelles sont les obligations des responsables de traitement ?",
            "Quels sont les droits des personnes concernées ?",
            "Quelles sont les pénalités en cas de violation du RGPD ?",
            "Comment le Digital Services Act réglemente-t-il les plateformes en ligne ?",
            "Quelle est la définition du consentement en matière de protection des données ?",
        ]

    def show_help(self):
        """Display help information"""
        help_text = """
╔══════════════════════════════════════════════════════════════════╗
║                   Assistant Juridique IA                         ║
║                       MENU D'AIDE                                ║
╚══════════════════════════════════════════════════════════════════╝

COMMANDES:
  help       - Afficher ce menu d'aide
  examples   - Afficher des exemples de questions
  history    - Afficher l'historique de conversation
  clear      - Effacer l'historique de conversation
  stats      - Afficher les statistiques du système
  quit/exit  - Quitter le chatbot

UTILISATION:
  Tapez simplement votre question sur les documents juridiques EU et
  appuyez sur Entrée. Le système va rechercher dans les documents
  juridiques et fournir des réponses pertinentes basées sur le graphe
  de connaissances.

CONSEILS:
  • Soyez spécifique dans vos questions
  • Utilisez la terminologie juridique quand possible
  • Posez des questions sur les définitions, exigences ou obligations
  • Référencez des règlements spécifiques (ex: RGPD, DSA)

EXEMPLES:
  • Quelles sont les exigences du RGPD pour le traitement des données ?
  • Comment sont définies les données personnelles ?
  • Quels sont les droits des personnes concernées ?
  • Quelles pénalités existent en cas de non-conformité ?
"""
        print(help_text)

    def show_examples(self):
        """Show example questions"""
        print("\n" + "="*70)
        print("EXEMPLES DE QUESTIONS:")
        print("="*70)
        for i, query in enumerate(self.get_suggestion_queries(), 1):
            print(f"{i}. {query}")
        print("="*70 + "\n")

    def show_history(self):
        """Show conversation history"""
        if not self.history:
            print("\n📜 Aucun historique de conversation.\n")
            return

        print("\n" + "="*70)
        print("HISTORIQUE DE CONVERSATION:")
        print("="*70)

        for i, item in enumerate(self.history, 1):
            timestamp = item["timestamp"][:19]  # Remove microseconds
            print(f"\n[{i}] {timestamp}")
            print(f"Q: {item['query']}")
            print(f"R: {item['answer'][:100]}...")
            print(f"   Confiance: {item['confidence']:.0%}")

        print("="*70 + "\n")

    def show_stats(self):
        """Show system statistics"""
        num_docs = len(self.rag_system.documents)
        num_conversations = len(self.history)

        graph = self.rag_system.knowledge_graph
        num_nodes = graph.graph.number_of_nodes() if graph.graph else 0
        num_edges = graph.graph.number_of_edges() if graph.graph else 0

        stats = f"""
╔══════════════════════════════════════════════════════════════════╗
║                   STATISTIQUES DU SYSTÈME                        ║
╚══════════════════════════════════════════════════════════════════╝

📄 Documents indexés:         {num_docs}
🕸️  Nœuds du graphe:          {num_nodes}
🔗 Liens du graphe:           {num_edges}
💬 Conversations cette session: {num_conversations}
"""
        print(stats)

    def process_command(self, user_input: str) -> bool:
        """
        Process special commands

        Args:
            user_input: User input string

        Returns:
            True if command was processed, False otherwise
        """
        command = user_input.lower().strip()

        if command in ["help", "?", "/help"]:
            self.show_help()
            return True

        elif command in ["examples", "ex", "/examples"]:
            self.show_examples()
            return True

        elif command in ["history", "hist", "/history"]:
            self.show_history()
            return True

        elif command in ["clear", "/clear"]:
            self.history = []
            print("\n✓ Historique de conversation effacé.\n")
            return True

        elif command in ["stats", "statistics", "/stats"]:
            self.show_stats()
            return True

        elif command in ["quit", "exit", "q", "/quit", "/exit"]:
            return True

        return False

    def run(self):
        """
        Run interactive chatbot session
        """
        # Welcome message
        print("\n" + "="*70)
        print("╔══════════════════════════════════════════════════════════════════╗")
        print("║         SYSTÈME DE CLASSIFICATION & Q&R JURIDIQUE EU            ║")
        print("║              Chatbot propulsé par Graph-RAG                      ║")
        print("╚══════════════════════════════════════════════════════════════════╝")
        print("="*70)
        print(f"\n{self.welcome_message}\n")
        print("Tapez 'help' pour les commandes, 'examples' pour des exemples, ou 'quit' pour quitter.\n")

        while True:
            try:
                # Get user input
                user_input = input("Vous: ").strip()

                if not user_input:
                    continue

                # Check for commands
                if self.process_command(user_input):
                    if user_input.lower() in ["quit", "exit", "q", "/quit", "/exit"]:
                        print("\n👋 Merci d'avoir utilisé l'Assistant Juridique IA !")
                        print("Au revoir !\n")
                        break
                    continue

                # Process question with RAG
                print("\n🔍 Recherche dans les documents juridiques...\n")

                response = self.rag_system.answer_question(user_input)

                # Display response
                formatted_response = self.format_response(response)
                print(formatted_response)

                # Add to history
                self.add_to_history(user_input, response)

                print()  # Blank line for readability

            except KeyboardInterrupt:
                print("\n\n👋 Session interrompue. Au revoir !\n")
                break

            except Exception as e:
                logger.error(f"Erreur lors du traitement de la requête: {e}")
                print(f"\n❌ Erreur: {e}\n")


def main():
    """Main entry point"""
    # Configure logging
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}",
        level="WARNING"  # Only show warnings and errors in chatbot
    )

    # Run chatbot
    chatbot = LegalDocumentChatbot()
    chatbot.run()


if __name__ == "__main__":
    main()
