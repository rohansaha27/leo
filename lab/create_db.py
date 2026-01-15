from pymilvus import MilvusClient
import os

# Connect to the default database first
# Use milvus hostname when running in Docker, localhost otherwise
milvus_host = os.getenv("MILVUS_URI", "http://localhost:19530")
client = MilvusClient(
    uri=milvus_host
)

db_name = "lightrag"

# Check if it exists, if not, create it
if db_name not in client.list_databases():
    client.create_database(db_name)
    print(f"Database '{db_name}' created successfully.")
else:
    print(f"Database '{db_name}' already exists.")