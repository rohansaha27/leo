"""
Async Test Script for RAG System.
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get project root for file paths
project_root = os.path.dirname(os.path.abspath(__file__))

try:
    from app.rag.tool import init_rag, insert_data
    from app.rag.types import RAGConfig
except ImportError:
    from tools.rag.tool import init_rag, insert_data
    from tools.rag.types import RAGConfig

async def main():
    
    print("=== Inserting Data ===\n")
    
    # ---------------------------------------------------------
    # Step 1: Initialize
    # ---------------------------------------------------------
    print("1. Initializing RAG system...")
    try:
        config = RAGConfig(graph_storage="Neo4JStorage", vector_storage="MilvusVectorDBStorage")
        await init_rag(llm_model_func="Azure", embedding_func="Azure", embedding_dim=1536, config=config)
    except Exception as e:
        print(f"✗ Failed to initialize RAG: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # ---------------------------------------------------------
    # Step 2: Insert
    # ---------------------------------------------------------
    print("2. Inserting document...")
    sample_file = os.path.join(project_root, "../data/", "Traffica.pdf")

    # Ensure sample file exists for the test
    if os.path.exists(sample_file):
        print(f"✓ Found file at '{sample_file}'")

    try:
        # We await the core insertion function directly
        await insert_data("local", sample_file)
        print(f"✓ Successfully inserted '{sample_file}'")
    except Exception as e:
        print(f"✗ Failed to insert document: {e}")
        return

if __name__ == "__main__":
    asyncio.run(main())