"""
Clear Milvus Collections

This script clears the chunks, entities, and relationships collections 
from the Milvus database.
"""
import os
from pymilvus import connections, utility
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def clear_milvus_collections():
    """Clear the chunks, entities, and relationships collections from Milvus."""
    
    # Get connection parameters from environment
    milvus_uri = os.getenv("MILVUS_URI", "http://localhost:19530")
    milvus_user = os.getenv("MILVUS_USER", "")
    milvus_password = os.getenv("MILVUS_PASSWORD", "")
    milvus_db = os.getenv("MILVUS_DB_NAME", "lightrag")
    
    # Parse host and port from URI
    uri_parts = milvus_uri.replace("http://", "").replace("https://", "")
    if ":" in uri_parts:
        host, port = uri_parts.split(":")
        port = int(port)
    else:
        host = uri_parts
        port = 19530
    
    print(f"Connecting to Milvus at {host}:{port}, database: {milvus_db}")
    
    # Connect to Milvus
    connections.connect(
        alias="default",
        host=host,
        port=port,
        user=milvus_user if milvus_user else None,
        password=milvus_password if milvus_password else None,
        db_name=milvus_db
    )
    
    # Collections to clear
    collections = ["chunks", "entities", "relationships"]
    
    for collection_name in collections:
        if utility.has_collection(collection_name):
            print(f"Dropping collection: {collection_name}")
            utility.drop_collection(collection_name)
            print(f"✓ Collection '{collection_name}' dropped successfully")
        else:
            print(f"✗ Collection '{collection_name}' does not exist")
    
    # Disconnect
    connections.disconnect("default")
    print("\nAll specified collections have been cleared.")


if __name__ == "__main__":
    try:
        clear_milvus_collections()
    except Exception as e:
        print(f"Error: {e}")
        raise
