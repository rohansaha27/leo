# src/tools/rag/tool.py
from __future__ import annotations
import os
import asyncio
from typing import Any, Dict, Optional, Tuple, Callable, Literal
from functools import partial
from pydantic import BaseModel

from lightrag import LightRAG, QueryParam as LightRAGQueryParam
from lightrag.kg.shared_storage import initialize_pipeline_status
from lightrag.utils import EmbeddingFunc
from lightrag.llm.hf import hf_model_complete, hf_embed
from transformers import AutoModel, AutoTokenizer
from .types import (
    QueryParam, 
    RAGConfig, 
    PostgresConfig,
    RAGInitArgs,
    RAGInsertDataArgs,
    RAGQueryArgs,
    RAGCleanupArgs
)
from . import core

from .config import azure_embedding_func
from .config import azure_llm_model_func

from lightrag.llm.bedrock import bedrock_complete, bedrock_embed
from lightrag.rerank import cohere_rerank

# Multi-file support 
import textract

# Setup
WORKING_DIR = "./store"
os.makedirs(WORKING_DIR, exist_ok=True)

# Global RAG instance to reuse - lock created at module import to avoid race conditions
_rag_instance = None
_rag_lock = asyncio.Lock()

async def init_rag(
    config: RAGConfig = None,
    llm_model_name=  None,
    llm_model_func = None,
    embedding_func = None,
    embedding_name = None,
    rerank_enabled = None, 
    embedding_dim: int = 1024, 
) -> LightRAG:
    """
    - name: init_rag
      summary: "Initialize RAG system with configurable parameters."
      description: |
        Initialize the RAG (Retrieval Augmented Generation) system with configurable embedding functions,
        LLM models, and optional reranking. Returns a configured LightRAG instance ready for document
        insertion and querying.
      params:
        config:
          type: object
          required: false
          description: RAG configuration parameters including storage settings and chunk parameters.
          example: |
            {
                "working_dir": "./custom_store",
                "chunk_token_size": 1200,
                "chunk_overlap_token_size": 100
            }
        embedding_func:
          type: object
          required: false
          description: Custom embedding function. Defaults to BAAI/bge-m3 if not provided.
        llm_model_func:
          type: object
          required: false
          description: Custom LLM function. Defaults to Bedrock Claude if not provided.
        rerank_enabled:
          type: boolean
          required: false
          description: Enable Cohere reranking for improved retrieval quality.
          example: true
      returns:
        success:
          type: object
          description: Initialized LightRAG instance ready for use.
        error:
          type: object
          schema: { "tool": "string", "ok": "boolean", "error": "string" }
    """
    global _rag_instance
    
    # Use lock to prevent race conditions in initialization
    async with _rag_lock:
        if _rag_instance is not None:
            return _rag_instance
    
    # Use defaults if not provided
    if config is None:
        config = RAGConfig()
    
    working_dir = config.working_dir or WORKING_DIR

    if embedding_func == "Azure":
        embedding_func = EmbeddingFunc(
            embedding_dim=embedding_dim,  # Azure OpenAI embedding dimension
            max_token_size=8192,
            func=azure_embedding_func,
        )
    elif embedding_func == "HuggingFace":
        embedding_func = EmbeddingFunc(
            embedding_dim=embedding_dim,  
            max_token_size=512,
            func=lambda texts: hf_embed(
                texts,
                tokenizer=AutoTokenizer.from_pretrained(embedding_name),
                embed_model=AutoModel.from_pretrained(embedding_name),
            ),
        )
    elif embedding_name == "Bedrock": 
        embedding_func=EmbeddingFunc(
            embedding_dim=1024, max_token_size=8192, func=bedrock_embed
        ),
    elif embedding_func is None:
        embedding_func = EmbeddingFunc(
            embedding_dim=1024,  
            max_token_size=512,
            func=lambda texts: hf_embed(
                texts,
                tokenizer=AutoTokenizer.from_pretrained("BAAI/bge-m3"),
                embed_model=AutoModel.from_pretrained("BAAI/bge-m3"),
            ),
        )

    if llm_model_func == "Azure":
        llm_model_func = azure_llm_model_func
    elif llm_model_func == "HuggingFace":
        llm_model_func = lambda prompt, **kwargs: hf_model_complete(
            prompt,
            tokenizer=AutoTokenizer.from_pretrained(llm_model_name),
            model=AutoModel.from_pretrained(llm_model_name),
            **kwargs,
        )
    elif llm_model_func == "Bedrock":
        llm_model_func = bedrock_complete        
    elif llm_model_func is None:
        llm_model_func = bedrock_complete
        llm_model_name = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    
    
    # Initialize RAG with Reranking Model 
    if rerank_enabled: 
        rerank_model_func = partial(
            cohere_rerank, 
            model=os.getenv("RERANK_MODEL"),
            api_key=os.getenv("RERANK_BINDING_API_KEY"),
            base_url=os.getenv("RERANK_BINDING_HOST"),
        )
    else: 
        rerank_model_func = None

    try:
        rag = LightRAG(
            working_dir=working_dir,
            embedding_func=embedding_func,
            llm_model_func=llm_model_func,
            llm_model_name=llm_model_name,  
            graph_storage=config.graph_storage,
            vector_storage=config.vector_storage,
            chunk_token_size=config.chunk_token_size,
            chunk_overlap_token_size=config.chunk_overlap_token_size,
            max_parallel_insert=config.max_parallel_insert,
            llm_model_max_async=config.llm_model_max_async,
            rerank_model_func=rerank_model_func,
        )
        
        await rag.initialize_storages()
        await initialize_pipeline_status()
        print(f"Rag Initialized")
        if rerank_enabled:
            print("Rerank: Enabled")
        else:
            print("Rerank: Disabled")

        _rag_instance = rag
        return rag
    except Exception as e:
        print(f"Failed to initialize RAG: {e}")
        raise

async def get_rag_instance() -> LightRAG:
    """Get the global RAG instance. Must be called after init_rag."""
    global _rag_instance
    if _rag_instance is None:
        raise RuntimeError("RAG not initialized. Call init_rag() first.")
    return _rag_instance

async def insert_data(
    source_type: Literal["postgres", "local"], 
    filepath: str = "", 
    postgres_config: PostgresConfig = None
) -> str:
    """
    - name: insert_data
      summary: "Insert documents into RAG system from local files or PostgreSQL."
      description: |
        Insert documents into the RAG system from either local files (using textract for parsing)
        or PostgreSQL database tables. Supports various file formats including PDF, DOCX, TXT.
      params:
        source_type:
          type: string
          required: true
          description: Type of data source - either "local" for files or "postgres" for database.
          example: "local"
        filepath:
          type: string
          required: false
          description: Path to local file (required if source_type is "local").
          example: "./documents/report.pdf"
        postgres_config:
          type: object
          required: false
          description: PostgreSQL configuration (required if source_type is "postgres").
          example: |
            {
                "host": "localhost",
                "port": 5432,
                "database": "mydb",
                "user": "username",
                "password": "password",
                "table": "documents"
            }
      returns:
        success:
          type: string
          description: Success message confirming data insertion.
        error:
          type: object
          schema: { "tool": "string", "ok": "boolean", "error": "string" }
    """
    try:
        rag = await init_rag()
        
        if source_type == "local":
            if not filepath:
                raise ValueError("filepath is required when source_type is 'local'")
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            text_content = textract.process(filepath)
            await rag.ainsert(text_content.decode('utf-8'))
        
            return f"Successfully inserted content from {filepath}"
        
        elif source_type == "postgres":
            if not postgres_config:
                raise ValueError("postgres_config is required when source_type is 'postgres'")
            
            # Load data from PostgreSQL
            text_content = await core.load_postgres(postgres_config)
            await rag.ainsert(text_content)
            
            return f"Successfully inserted PostgreSQL data from table '{postgres_config.table}'"
        
        else:
            raise ValueError(f"Unsupported source_type: {source_type}")
    except Exception as e:
        print(f"Error in insert_data:", str(e))
        return {
            "tool": "insert_data",
            "ok": False,
            "source_type": source_type,
            "error": str(e),
        }

async def query_rag(query: str, param: QueryParam) -> str:
    """
    - name: query_rag
      summary: "Execute a RAG query with specified parameters."
      description: |
        Execute a query against the RAG system using different modes (naive, local, global, hybrid)
        with configurable top-k retrieval and optional reranking.
      params:
        query:
          type: string
          required: true
          description: The query string to search for in the RAG system.
          example: "What are the main features of the product?"
        param:
          type: object
          required: true
          description: Query parameters including mode, top_k, and reranking settings.
          example: |
            {
                "mode": "hybrid",
                "top_k": 10,
                "enable_rerank": true
            }
      returns:
        success:
          type: string
          description: Generated response based on retrieved context.
        error:
          type: object
          schema: { "tool": "string", "ok": "boolean", "error": "string" }
    """
    try:
        rag = await init_rag()
        
        # Convert custom QueryParam to LightRAG's QueryParam
        lightrag_param = LightRAGQueryParam(
            mode=param.mode,
            top_k=param.top_k,
            enable_rerank=param.enable_rerank
        )
        
        # Execute the query
        return await rag.aquery(query, param=lightrag_param)
    except Exception as e:
        print(f"Error in query_rag:", str(e))
        return {
            "tool": "query_rag",
            "ok": False,
            "query": query,
            "error": str(e),
        }

async def cleanup_rag() -> str:
    """
    - name: cleanup_rag
      summary: "Clean up RAG system resources."
      description: |
        Properly clean up and finalize all RAG system resources including storage connections
        and cached instances. Should be called when done using the RAG system.
      params: {}
      returns:
        success:
          type: string
          description: Cleanup completion message.
        error:
          type: object
          schema: { "tool": "string", "ok": "boolean", "error": "string" }
    """
    try:
        global _rag_instance
        
        async with _rag_lock:
            if _rag_instance is not None:
                try:
                    # Check if the instance has the finalize_storages method
                    if hasattr(_rag_instance, 'finalize_storages'):
                        await _rag_instance.finalize_storages()
                    else:
                        print("Warning: RAG instance does not have finalize_storages method")
                except Exception as e:
                    print(f"Warning: Error during RAG cleanup: {e}")
                    # Don't re-raise the exception to allow graceful cleanup
                finally:
                    _rag_instance = None
                    print("RAG instance cleared")
        
        return "RAG cleanup completed successfully"
    except Exception as e:
        print(f"Error in cleanup_rag:", str(e))
        return {
            "tool": "cleanup_rag",
            "ok": False,
            "error": str(e),
        }

# --- Register tools --- #
ArgsModel = type[BaseModel]
ReturnModel = Optional[type[BaseModel]]

TOOL_REGISTRY: Dict[str, Tuple[Callable[..., Any], ArgsModel, ReturnModel]] = {
    "init_rag": (init_rag, RAGInitArgs, None),
    "insert_data": (insert_data, RAGInsertDataArgs, None),
    "query_rag": (query_rag, RAGQueryArgs, None),
    "cleanup_rag": (cleanup_rag, RAGCleanupArgs, None),
}

# —— Unified entry point: First validate input parameters with Pydantic, then execute business function —— #
async def invoke_tool(tool_name: str, payload: dict) -> Any:
    try:
        func, args_model, return_model = TOOL_REGISTRY[tool_name]
    except KeyError:
        raise ValueError(f"Unknown tool: {tool_name}")

    args_obj = args_model(**payload)  # Validate + convert
    result = await func(**args_obj.model_dump())

    # If a return model is declared, normalization can be done here again
    return result

# —— Export JSON Schema (for remote UI/encapsulation layer use) —— #
def get_tool_specs() -> Dict[str, Dict[str, Any]]:
    specs: Dict[str, Dict[str, Any]] = {}
    for name, (_func, args_model, _ret_model) in TOOL_REGISTRY.items():
        specs[name] = {
            "name": name,
            "description": _func.__doc__ or "",
            "args_json_schema": args_model.model_json_schema(),
        }
    return specs