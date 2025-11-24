"""
Main Pipeline Orchestrator
Legal Document Classification and Graph-RAG System

This is the main entry point for the entire system.
Runs the complete pipeline from data fetching to chatbot deployment.
"""

import sys
import argparse
from pathlib import Path
from loguru import logger

from eurlex_fetcher_real import RealEURLexFetcher
from nlp_processor import LegalNLPProcessor
from graph_builder import LegalKnowledgeGraph
from graph_rag import GraphRAGSystem
from chatbot import LegalDocumentChatbot
from config import DATA_DIR


class LegalDocumentPipeline:
    """
    Complete pipeline orchestrator for legal document processing
    """

    def __init__(self):
        logger.info("Legal Document Pipeline initialized")

    def step_fetch_documents(self, limit: int = 500):
        """
        Step 1: Fetch REAL documents from EUR-Lex (multiple strategies)

        Args:
            limit: Maximum number of documents to fetch
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 1: Fetching REAL EUR-Lex Documents")
        logger.info("="*70 + "\n")

        fetcher = RealEURLexFetcher(DATA_DIR)
        count = fetcher.fetch_all_real(limit=limit)

        logger.success(f"✓ Fetched {count} REAL documents from EUR-Lex\n")

        return count

    def step_process_documents(self):
        """
        Step 2: Process documents with NLP
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 2: Processing Documents with NLP")
        logger.info("="*70 + "\n")

        processor = LegalNLPProcessor()
        count = processor.process_all()

        logger.success(f"✓ Processed {count} documents\n")

        return count

    def step_build_graph(self):
        """
        Step 3: Build knowledge graph
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 3: Building Knowledge Graph")
        logger.info("="*70 + "\n")

        graph = LegalKnowledgeGraph()
        graph.build_complete_graph()

        logger.success("✓ Knowledge graph built\n")

    def step_build_rag_index(self):
        """
        Step 4: Build RAG index (FAISS)
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 4: Building RAG Index")
        logger.info("="*70 + "\n")

        rag = GraphRAGSystem()
        rag.build_faiss_index()

        logger.success("✓ RAG index built\n")

    def step_run_chatbot(self):
        """
        Step 5: Run interactive chatbot
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 5: Running Chatbot")
        logger.info("="*70 + "\n")

        chatbot = LegalDocumentChatbot()
        chatbot.run()

    def run_full_pipeline(self, max_docs: int = 500):
        """
        Run complete pipeline from start to finish

        Args:
            max_docs: Maximum number of documents to process
        """
        logger.info("\n" + "="*70)
        logger.info("LEGAL DOCUMENT CLASSIFICATION & GRAPH-RAG SYSTEM")
        logger.info("Full Pipeline Execution")
        logger.info("="*70 + "\n")

        try:
            # Step 1: Fetch documents
            self.step_fetch_documents(limit=max_docs)

            # Step 2: Process with NLP
            self.step_process_documents()

            # Step 3: Build graph
            self.step_build_graph()

            # Step 4: Build RAG index
            self.step_build_rag_index()

            # Step 5: Run chatbot
            logger.info("\n" + "="*70)
            logger.success("✓ PIPELINE COMPLETE!")
            logger.info("="*70 + "\n")

            logger.info("Starting interactive chatbot...\n")
            self.step_run_chatbot()

        except Exception as e:
            logger.error(f"\n❌ Pipeline failed: {e}\n")
            raise

    def check_data_status(self):
        """
        Check status of data directories
        """
        raw_docs = len(list((DATA_DIR / "raw").glob("*.json")))
        processed_docs = len(list((DATA_DIR / "processed").glob("*.json")))
        graph_exists = (DATA_DIR / "graphs" / "legal_knowledge_graph.pkl").exists()
        index_exists = (DATA_DIR / "embeddings" / "faiss_index.bin").exists()

        status = f"""
╔══════════════════════════════════════════════════════════════════╗
║                       DATA STATUS                                ║
╚══════════════════════════════════════════════════════════════════╝

📥 Raw documents:        {raw_docs}
⚙️  Processed documents:  {processed_docs}
🕸️  Knowledge graph:      {'✓ Built' if graph_exists else '✗ Not built'}
🔍 RAG index:            {'✓ Built' if index_exists else '✗ Not built'}

NEXT STEPS:
"""
        if raw_docs == 0:
            status += "  1. Run: python main.py --step fetch\n"
        elif processed_docs == 0:
            status += "  1. Run: python main.py --step process\n"
        elif not graph_exists:
            status += "  1. Run: python main.py --step graph\n"
        elif not index_exists:
            status += "  1. Run: python main.py --step index\n"
        else:
            status += "  ✓ All data ready! Run: python main.py --step chatbot\n"

        print(status)


def setup_logging(verbose: bool = False):
    """
    Configure logging

    Args:
        verbose: Whether to show debug messages
    """
    logger.remove()

    log_level = "DEBUG" if verbose else "INFO"

    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level=log_level,
        colorize=True
    )

    # Also log to file
    log_file = Path("logs/pipeline.log")
    log_file.parent.mkdir(exist_ok=True)

    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
        level="DEBUG",
        rotation="10 MB"
    )


def main():
    """
    Main entry point with CLI argument parsing
    """
    parser = argparse.ArgumentParser(
        description="Legal Document Classification & Graph-RAG System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --full                    # Run complete pipeline
  python main.py --step fetch              # Only fetch documents
  python main.py --step process            # Only process documents
  python main.py --step graph              # Only build graph
  python main.py --step index              # Only build RAG index
  python main.py --step chatbot            # Only run chatbot
  python main.py --status                  # Check data status

For more information, see README.md
        """
    )

    parser.add_argument(
        "--full",
        action="store_true",
        help="Run complete pipeline (fetch, process, graph, index, chatbot)"
    )

    parser.add_argument(
        "--step",
        choices=["fetch", "process", "graph", "index", "chatbot"],
        help="Run specific pipeline step"
    )

    parser.add_argument(
        "--max-docs",
        type=int,
        default=500,
        help="Maximum number of documents to fetch (default: 500)"
    )

    parser.add_argument(
        "--status",
        action="store_true",
        help="Show data status and next steps"
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(verbose=args.verbose)

    # Create pipeline
    pipeline = LegalDocumentPipeline()

    try:
        if args.status:
            pipeline.check_data_status()

        elif args.full:
            pipeline.run_full_pipeline(max_docs=args.max_docs)

        elif args.step == "fetch":
            pipeline.step_fetch_documents(limit=args.max_docs)

        elif args.step == "process":
            pipeline.step_process_documents()

        elif args.step == "graph":
            pipeline.step_build_graph()

        elif args.step == "index":
            pipeline.step_build_rag_index()

        elif args.step == "chatbot":
            pipeline.step_run_chatbot()

        else:
            parser.print_help()
            print("\n")
            pipeline.check_data_status()

    except KeyboardInterrupt:
        logger.warning("\n\nPipeline interrupted by user\n")
        sys.exit(0)

    except Exception as e:
        logger.error(f"\n❌ Error: {e}\n")
        if args.verbose:
            logger.exception(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
