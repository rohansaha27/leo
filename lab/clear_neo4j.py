# Import required libraries
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

try: 
    load_dotenv()
    print("Environment variables loaded successfully")
except Exception as e:
    print(f"Error loading environment variables: {e}")

# Neo4j cleanup function
def cleanup_neo4j():
    """Delete all nodes and relationships from Neo4j database 'chunk-entity-relation'."""
    
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_username = os.getenv("NEO4J_USERNAME", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "mysecretpassword")
    database_name = "neo4j"  # Specific database to clean
    
    driver = None
    try:
        # Connect to Neo4j
        driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
        
        with driver.session(database=database_name) as session:
            # Delete all relationships first
            result = session.run("MATCH ()-[r]->() DELETE r")
            print(f"✓ Deleted all relationships from '{database_name}'")
            
            # Then delete all nodes
            result = session.run("MATCH (n) DELETE n")
            print(f"✓ Deleted all nodes from '{database_name}'")
            
            # Verify cleanup
            count_result = session.run("MATCH (n) RETURN count(n) as count")
            node_count = count_result.single()["count"]
            
            if node_count == 0:
                print(f"✓ Neo4j cleanup successful - '{database_name}' is empty")
            else:
                print(f"⚠ Warning: {node_count} nodes still remain in '{database_name}'")
                
    except Exception as e:
        print(f"✗ Error during Neo4j cleanup: {e}")
        raise
    finally:
        if driver:
            driver.close()


def main():
    cleanup_neo4j()


if __name__ == "__main__":
    main() 
