"""
LangChain Agent with RAG System Integration

This script sets up a LangChain agent that uses the RAG system to answer questions
about stored documents using the ask_knowledge_base tool.

Can be run as:
1. Standalone script: python -m app.agent
2. FastAPI service: uvicorn app.agent:app --host 0.0.0.0 --port 8000
"""
import os
import asyncio
from typing import Optional, Dict, Any
from langchain_openai import AzureChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

try:
    from .rag.tool import query_rag, init_rag
    from .rag.types import QueryParam, RAGConfig
except ImportError:
    from rag.tool import query_rag, init_rag
    from rag.types import QueryParam, RAGConfig

# Load environment variables
load_dotenv()

# FastAPI setup (only imported if running as API)
try:
    from fastapi import FastAPI, HTTPException, UploadFile, File
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel, Field
    from contextlib import asynccontextmanager
    import shutil
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False


@tool
async def ask_knowledge_base(query: str) -> str:
    """
    Query the RAG knowledge base to retrieve information from stored documents.
    
    Args:
        query: The question or query string to search in the knowledge base
        
    Returns:
        The answer retrieved from the knowledge base
    """
    # Instantiate QueryParam with default values
    param = QueryParam(
        mode="mix",
    )
    
    # Call the async query_rag function
    result = await query_rag(query, param)
    return result


async def create_agent():
    """
    Create and configure the LangChain agent with RAG capabilities.
    
    Returns:
        Configured AgentExecutor instance
    """
    # Initialize the RAG system (must be done before using the agent)
    config = RAGConfig(graph_storage="Neo4JStorage", vector_storage="MilvusVectorDBStorage")
    await init_rag(llm_model_func="Azure", embedding_func="Azure", embedding_dim=1536, config=config)
    
    # Initialize the Azure OpenAI LLM
    llm = AzureChatOpenAI(
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
        temperature=1
    )
    
    # Define the tools available to the agent
    tools = [ask_knowledge_base]
    
    # Create the prompt template with system message
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful assistant. You must use the 'ask_knowledge_base' tool to answer questions about the stored documents. Do not answer from your own knowledge."),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    # Create the OpenAI Tools Agent
    agent = create_openai_tools_agent(llm, tools, prompt)
    
    # Create the agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )
    
    return agent_executor


async def main():
    """
    Main execution flow for the LangChain RAG agent.
    """
    try:
        # Create the agent
        agent_executor = await create_agent()
        
        # Example usage - you can modify this or make it interactive
        print("\n" + "="*60)
        print("LangChain RAG Agent Ready")
        print("="*60 + "\n")
        
        # Example query
        query = "What information is available in the knowledge base?"
        print(f"Query: {query}\n")
        
        # Execute the agent (ainvoke for async execution)
        response = await agent_executor.ainvoke({
            "input": query
        })
        
        print(f"\nAgent Response: {response['output']}")
        
    except Exception as e:
        print(f"Error running agent: {e}")
        raise


# ============================================================================
# FastAPI Integration (Optional - only used when running as API server)
# ============================================================================

if FASTAPI_AVAILABLE:
    # Global agent instance
    _agent_executor = None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Initialize agent on startup and cleanup on shutdown."""
        global _agent_executor
        print("Initializing RAG Agent...")
        _agent_executor = await create_agent()
        print("RAG Agent initialized successfully!")
        yield
        print("Shutting down RAG Agent...")

    # Initialize FastAPI app
    app = FastAPI(
        title="RAG Agent API",
        description="REST API for querying the RAG knowledge base",
        version="1.0.0",
        lifespan=lifespan
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request/Response Models
    class QueryRequest(BaseModel):
        """Request model for querying the knowledge base."""
        query: str = Field(..., description="The question to ask the knowledge base", min_length=1)
        include_steps: bool = Field(default=False, description="Include intermediate reasoning steps")

    class QueryResponse(BaseModel):
        """Response model for query results."""
        answer: str = Field(..., description="The agent's answer")
        steps: Optional[list[Dict[str, Any]]] = Field(None, description="Intermediate reasoning steps")

    class HealthResponse(BaseModel):
        """Health check response."""
        status: str
        agent_ready: bool

    class InitResponse(BaseModel):
        """Response model for RAG initialization."""
        success: bool
        message: str

    class DocumentItem(BaseModel):
        """Individual document item."""
        id: str
        name: str
        status: str

    class DocumentListResponse(BaseModel):
        """Response model for document list."""
        documents: list[DocumentItem]

    # API Endpoints
    @app.get("/", response_model=Dict[str, str])
    async def root():
        """Root endpoint with API information."""
        return {
            "message": "RAG Agent API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health"
        }

    @app.get("/health", response_model=HealthResponse)
    async def health_check():
        """Health check endpoint."""
        return HealthResponse(
            status="healthy",
            agent_ready=_agent_executor is not None
        )

    @app.get("/documents", response_model=DocumentListResponse)
    async def list_documents():
        """List all uploaded documents."""
        try:
            # Determine data directory based on environment
            data_dir = "/app/data" if os.path.exists("/app/data") else os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
            
            documents = []
            if os.path.exists(data_dir):
                for filename in os.listdir(data_dir):
                    file_path = os.path.join(data_dir, filename)
                    if os.path.isfile(file_path):
                        documents.append(DocumentItem(
                            id=filename,
                            name=filename,
                            status="Indexed"
                        ))
            
            return DocumentListResponse(documents=documents)
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")

    @app.delete("/documents/{filename}", response_model=InitResponse)
    async def delete_document(filename: str):
        """Delete a specific document from all systems."""
        try:
            from .rag.tool import get_rag_instance
            import json
            
            # Determine data directory based on environment
            data_dir = "/app/data" if os.path.exists("/app/data") else os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
            file_path = os.path.join(data_dir, filename)
            
            if not os.path.exists(file_path):
                raise HTTPException(status_code=404, detail=f"File not found: {filename}")
            
            # Get document ID from mapping file
            store_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "store")
            mapping_file = os.path.join(store_dir, "filename_to_docid.json")
            
            doc_id = None
            if os.path.exists(mapping_file):
                with open(mapping_file, 'r') as f:
                    mapping = json.load(f)
                    doc_id = mapping.get(filename)
            
            if not doc_id:
                raise HTTPException(status_code=404, detail=f"Document ID not found for {filename}")
            
            # Get RAG instance and delete document using LightRAG's built-in method
            rag = await get_rag_instance()
            await rag.adelete_by_doc_id(doc_id)
            
            # Remove from mapping file
            if os.path.exists(mapping_file):
                with open(mapping_file, 'r') as f:
                    mapping = json.load(f)
                if filename in mapping:
                    del mapping[filename]
                with open(mapping_file, 'w') as f:
                    json.dump(mapping, f, indent=2)
            
            # Delete file from /data directory
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return InitResponse(
                success=True,
                message=f"Document {filename} deleted successfully from all systems"
            )
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")

    @app.post("/query", response_model=QueryResponse)
    async def query_knowledge_base(request: QueryRequest):
        """
        Query the RAG knowledge base.
        
        Args:
            request: Query request containing the question
            
        Returns:
            QueryResponse with the answer and optional reasoning steps
        """
        if _agent_executor is None:
            raise HTTPException(status_code=503, detail="Agent not initialized")
        
        try:
            # Execute the agent
            response = await _agent_executor.ainvoke({
                "input": request.query
            })
            
            # Extract answer
            answer = response.get("output", "")
            
            # Optionally include intermediate steps
            steps = None
            if request.include_steps and "intermediate_steps" in response:
                steps = [
                    {
                        "tool": step[0].tool if hasattr(step[0], 'tool') else "unknown",
                        "input": step[0].tool_input if hasattr(step[0], 'tool_input') else {},
                        "output": str(step[1])
                    }
                    for step in response["intermediate_steps"]
                ]
            
            return QueryResponse(answer=answer, steps=steps)
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

    @app.post("/upload")
    async def upload_file(file: UploadFile = File(...)):
        """
        Upload a file to the server's data directory and insert it into the RAG system.
        
        Args:
            file: The file to upload
            
        Returns:
            Success message with filename
        """
        try:
            from .rag.tool import insert_data
            import json
            import time
            
            # Determine data directory based on environment
            # Use /app/data in Docker, ./data locally
            data_dir = "/app/data" if os.path.exists("/app/data") else os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
            os.makedirs(data_dir, exist_ok=True)
            
            file_path = os.path.join(data_dir, file.filename)
            
            # Save the uploaded file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Get existing doc IDs before inserting
            store_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "store")
            doc_status_file = os.path.join(store_dir, "kv_store_doc_status.json")
            
            existing_doc_ids = set()
            if os.path.exists(doc_status_file):
                with open(doc_status_file, 'r') as f:
                    existing_docs = json.load(f)
                    existing_doc_ids = set(existing_docs.keys())
            
            # Insert the document into RAG
            await insert_data("local", file_path)
            
            # Wait a bit for the KV store to be updated and retry to find new doc ID
            new_doc_id = None
            for attempt in range(5):  # Try up to 5 times
                await asyncio.sleep(0.5)  # Wait 500ms between attempts
                
                if os.path.exists(doc_status_file):
                    with open(doc_status_file, 'r') as f:
                        current_docs = json.load(f)
                        current_doc_ids = set(current_docs.keys())
                        new_ids = current_doc_ids - existing_doc_ids
                        if new_ids:
                            new_doc_id = list(new_ids)[0]
                            break
            
            # Store filename to doc_id mapping
            if new_doc_id:
                os.makedirs(store_dir, exist_ok=True)
                mapping_file = os.path.join(store_dir, "filename_to_docid.json")
                
                mapping = {}
                if os.path.exists(mapping_file):
                    with open(mapping_file, 'r') as f:
                        try:
                            mapping = json.load(f)
                        except:
                            mapping = {}
                
                mapping[file.filename] = new_doc_id
                
                with open(mapping_file, 'w') as f:
                    json.dump(mapping, f, indent=2)
            
            return {"success": True, "filename": file.filename, "message": f"File {file.filename} uploaded and indexed successfully"}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

    @app.post("/clear", response_model=InitResponse)
    async def clear_all_data():
        """
        Clear all data from Neo4j and Milvus databases.
        Clears all documents, embeddings, and the local KV store.
        
        Returns:
            InitResponse with success status and message
        """
        try:
            from neo4j import GraphDatabase
            from pymilvus import connections, utility
            
            # Clear Neo4j
            neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            neo4j_username = os.getenv("NEO4J_USERNAME", "neo4j")
            neo4j_password = os.getenv("NEO4J_PASSWORD", "mysecretpassword")
            
            driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
            with driver.session(database="neo4j") as session:
                session.run("MATCH ()-[r]->() DELETE r")
                session.run("MATCH (n) DELETE n")
            driver.close()
            
            # Clear Milvus
            milvus_uri = os.getenv("MILVUS_URI", "http://localhost:19530")
            milvus_db = os.getenv("MILVUS_DB_NAME", "lightrag")
            
            uri_parts = milvus_uri.replace("http://", "").replace("https://", "")
            if ":" in uri_parts:
                host, port = uri_parts.split(":")
                port = int(port)
            else:
                host = uri_parts
                port = 19530
            
            connections.connect(alias="clear_conn", host=host, port=port, db_name=milvus_db)
            
            for collection_name in ["chunks", "entities", "relationships"]:
                if utility.has_collection(collection_name, using="clear_conn"):
                    utility.drop_collection(collection_name, using="clear_conn")
            
            connections.disconnect("clear_conn")
            
            # Clear /store directory files 
            store_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "store")
            if os.path.exists(store_dir):
                # Delete all KV store JSON files
                kv_files = [
                    "kv_store_doc_status.json",
                    "kv_store_entity_chunks.json",
                    "kv_store_full_docs.json",
                    "kv_store_full_entities.json",
                    "kv_store_full_relations.json",
                    "kv_store_llm_response_cache.json",
                    "kv_store_relation_chunks.json",
                    "kv_store_text_chunks.json",
                    "filename_to_docid.json"
                ]
                for filename in kv_files:
                    file_path = os.path.join(store_dir, filename)
                    if os.path.exists(file_path):
                        os.remove(file_path)
            
            # Clear /data directory completely
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
            if os.path.exists(data_dir):
                shutil.rmtree(data_dir)
                os.makedirs(data_dir, exist_ok=True)
            
            return InitResponse(
                success=True,
                message="All data cleared successfully from Neo4j, Milvus, local storage, and uploaded files"
            )
        
        except Exception as e:  
            raise HTTPException(status_code=500, detail=f"Clear failed: {str(e)}")

    @app.post("/init", response_model=InitResponse)
    async def initialize_rag():
        """
        Initialize the RAG system with Neo4j and Milvus storage.
        This creates the necessary database collections and structures.
        
        Returns:
            InitResponse with success status and message
        """
        try:
            config = RAGConfig(graph_storage="Neo4JStorage", vector_storage="MilvusVectorDBStorage")
            await init_rag(llm_model_func="Azure", embedding_func="Azure", embedding_dim=1536, config=config)
            
            return InitResponse(
                success=True,
                message="RAG system initialized successfully with Neo4j and Milvus storage"
            )
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Initialization failed: {str(e)}")


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
