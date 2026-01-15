# Leo - RAG Agent

## Overview

A LangChain-based conversational agent with Retrieval-Augmented Generation (RAG) capabilities, featuring a Chainlit web interface for interactive document querying. The agent leverages knowledge graphs and vector embeddings to provide accurate, context-aware responses from stored documents.

## Architecture

### Core Components

#### 1. **LangChain Agent Framework** (`app/agent.py`)
- **Agent Type**: OpenAI Tools Agent
- **LLM Provider**: Azure OpenAI (GPT models)
- **Execution**: AgentExecutor with error handling and verbose logging
- **Tools**: Single tool interface (`ask_knowledge_base`)

#### 2. **RAG System** (LightRAG)
- **Framework**: LightRAG-HKU
- **Storage Backends**:
  - **Graph Storage**: Neo4j (for knowledge graph relationships)
  - **Vector Storage**: Milvus (for semantic similarity search)

#### 3. **Embedding & LLM Layer** (`app/rag/config.py`)
- **Embeddings**: Azure OpenAI (text-embedding-ada-002, 1536 dimensions)
- **Language Model**: Azure OpenAI (configurable deployment)
- **Optional Support**: 
  - HuggingFace models (BAAI/bge-m3)
  - AWS Bedrock (Claude models)
  - Cohere reranking

### Data Flow

```
User Query (Chainlit UI)
    ↓
LangChain Agent (AgentExecutor)
    ↓
ask_knowledge_base Tool
    ↓
LightRAG Query Engine
    ↓
Parallel Retrieval:
    ├─ Neo4j (Knowledge Graph)
    └─ Milvus (Vector Embeddings)
    ↓
Azure OpenAI (Response Generation)
    ↓
Agent Response (Chainlit UI)
```

## Key Features

### Document Ingestion
- **File Formats**: PDF, DOCX, TXT (via textract)
- **PostgreSQL Integration**: Direct table ingestion
- **Chunking**: 400 tokens with 50-token overlap
- **Parallel Processing**: Configurable async operations

### Query Processing
- **Top-K Retrieval**: Default 20 results
- **Optional Reranking**: Cohere-based relevance scoring
- **Multi-modal Retrieval**: Combines graph traversal and semantic search
- **Caching**: LLM response caching for efficiency

### Configuration

#### RAG Configuration (`RAGConfig`)
```python
{
    "working_dir": "./store",
    "graph_storage": "Neo4JStorage",
    "vector_storage": "MilvusVectorDBStorage",
    "chunk_token_size": 400,
    "chunk_overlap_token_size": 50,
    "max_parallel_insert": 1,
    "llm_model_max_async": 1
}
```

#### Query Parameters (`QueryParam`)
```python
{
    "mode": "mix",
    "top_k": 20,
    "enable_rerank": False
}
```

## Technical Stack

### Dependencies
- **Agent Framework**: LangChain 0.3.27, langchain-openai 0.3.27
- **RAG Engine**: lightrag-hku
- **LLM/Embeddings**: Azure OpenAI, openai
- **Storage**: Neo4j (neo4j), Milvus (pymilvus), PostgreSQL (asyncpg)
- **Processing**: transformers, torch 2.7.1, textract
- **UI**: Chainlit
- **Utilities**: pydantic 2.11.7, python-dotenv, numpy <2.0

## Storage Architecture

### Knowledge Graph (Neo4j)
- Entities and relationships extracted from documents
- Graph traversal for contextual queries
- Persistent storage for document structure

### Vector Database (Milvus)
- 1536-dimensional embeddings (Azure OpenAI)
- Semantic similarity search
- Scalable for large document collections

### Key-Value Store (Local JSON)
- Document status tracking
- Entity/relation chunks
- LLM response caching
- Full document storage