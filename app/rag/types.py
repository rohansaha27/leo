# src/tools/rag/types.py
from typing import Literal, Optional
from pydantic import BaseModel, Field

class QueryParam(BaseModel):
    """Specifies the retrieval mode:
    - "local": Focuses on context-dependent information.
    - "global": Utilizes global knowledge.
    - "hybrid": Combines local and global retrieval methods.
    - "naive": Performs a basic search without advanced techniques.
    - "mix": Integrates knowledge graph and vector retrieval.
    """
    mode: Literal["local", "global", "hybrid", "naive", "mix", "bypass"]= Field(
        default="naive"
    )
    top_k: int = Field(
        default=20,
        description="Number of top results to retrieve"
    )
    enable_rerank: bool = Field(
        default=False,
        description="Whether to enable reranking of results"
    )

class DatabaseConfig(BaseModel):
    """Database connection configuration."""
    db_type: Literal["postgres", "local"] = Field(
        default="local",
        description="Type of database to connect to. 'local' uses file-based storage."
    )

class RAGConfig(BaseModel):
    """Configuration for RAG initialization."""
    working_dir: Optional[str] = Field(
        default=None,
        description="Working directory for RAG storage (defaults to ./store)"
    )
    graph_storage: str = Field(
        default="Neo4JStorage",
        description="Graph storage backend"
    )
    vector_storage: str = Field(
        default="PGVectorStorage",
        description="Vector storage backend"
    )
    chunk_token_size: int = Field(
        default=400,
        description="Size of text chunks for processing"
    )
    chunk_overlap_token_size: int = Field(
        default=50,
        description="Overlap size between text chunks"
    )
    max_parallel_insert: int = Field(
        default=1,
        description="Maximum parallel document insertions"
    )
    llm_model_max_async: int = Field(
        default=1,
        description="Maximum async LLM operations"
    )
    rerank_enabled: Optional[bool] = Field(
        default=False,
        description="Whether reranking is enabled"
    )

class PostgresConfig(BaseModel):
    """PostgreSQL database connection configuration."""
    host: str = Field(
        default="localhost",
        description="PostgreSQL server host"
    )
    port: int = Field(
        default=5432,
        description="PostgreSQL server port"
    )
    database: str = Field(
        description="PostgreSQL database name"
    )
    user: str = Field(
        description="PostgreSQL username"
    )
    password: str = Field(
        description="PostgreSQL password"
    )
    table: str = Field(
        description="PostgreSQL table name to query data from"
    )

class RAGInitArgs(BaseModel):
    config: Optional[RAGConfig] = Field(
        default=None,
        description="RAG configuration parameters"
    )
    llm_model_name: Optional[str] = Field(
        default=None,
        description="Name of the LLM model to use"
    )
    llm_model_func: Optional[str] = Field(
        default=None,
        description="Custom LLM function identifier (e.g., 'Azure', 'HuggingFace', 'Bedrock')"
    )
    embedding_func: Optional[str] = Field(
        default=None,
        description="Custom embedding function identifier (e.g., 'Azure', 'HuggingFace', 'Bedrock')"
    )
    embedding_name: Optional[str] = Field(
        default=None,
        description="Name of the embedding model to use"
    )
    rerank_enabled: Optional[bool] = Field(
        default=None,
        description="Enable Cohere reranking"
    )
    embedding_dim: int = Field(
        default=1024,
        description="Dimension of the embedding vectors (e.g., 1536 for Azure text-embedding-3-small, 1024 for BAAI/bge-m3)"
    )

class RAGInsertDataArgs(BaseModel):
    source_type: Literal["postgres", "local"] = Field(
        description="Type of data source"
    )
    filepath: Optional[str] = Field(
        default="",
        description="Path to local file"
    )
    postgres_config: Optional[PostgresConfig] = Field(
        default=None,
        description="PostgreSQL configuration"
    )

class RAGQueryArgs(BaseModel):
    query: str = Field(
        description="Query string to search for"
    )
    param: QueryParam = Field(
        description="Query parameters"
    )

class RAGCleanupArgs(BaseModel):
    pass  
