# RAG Tool

This tool implements Retrieval-Augmented Generation using LightRAG, providing flexible ingestion, chunking, storage, and reranking for high-quality answers over your documents. This tool is currently configured to use "BAAI/bge-m3" as the embedding model locally and "anthropic.claude-3-5-sonnet-20241022-v2:0" as the LLM using AWS Bedrock. These can be flexibly configured depending on the use case. 

## Features 
- **Custom Chunking:** User-defined chunk size/overlap/tokenization; defaults to balanced parameters when unspecified.
- **Multi-format Import:** Ingests `.docx`, `.csv`, `.pdf`, `.txt`.
- **DB Writing:** Persists chunks/data to PostgreSQL vector DB and Neo4j Graph DB.
- **Graph DB Implementation:** Creates nodes and relations for document, chunk, entity, and relation graphs automatically.
- **PostgreSQL Table Selection:** Tool can read from a PostgreSQL table to insert data into the RAG system. 
- **Reranking:** Post-retrieval reranking to improve answer relevance (disabled by default). 

## Tool Modules
- `tool.py` functions:
  - `init_rag(config, embedding_func, llm_model_func, rerank_enabled)`: Initializes LightRAG with storage + chunking settings; optional custom embeddings/LLM. Uses balanced defaults when unspecified. Enables reranking via env variables (`RERANK_MODEL`, `RERANK_BINDING_API_KEY`, `RERANK_BINDING_HOST`). 
  - `insert_data(source_type, filepath, postgres_config)`: Inserts content from local files (`.pdf/.docx/.txt` via `textract`) or PostgreSQL (table/connection from `PostgresConfig`). 
  - `query_rag(query, param)`: Runs RAG query with modes (`naive`, `local`, `global`, `hybrid`, `mix`), `top_k`, and optional rerank; returns generated answer.
  - `cleanup_rag()`: Finalizes storages and clears the cached RAG instance.

## How It Works
1. Initialize RAG instance with the desired parameters. 
2. Import documents and normalize text per file type.
3. Chunk text with user-specified or balanced defaults.
4. Embed chunks and write to vector DB; create graph nodes/relatibons.
5. Retrieve relevant chunks; rerank results.
6. Compose final answer with citations.

## Dependencies
- **LightRAG**: RAG pipeline primitives (chunking, retrieval, reranking).
- **Embeddings/LLM**: e.g., AWS Bedrock or local models configured via environment.
- **PostgreSQL + pgvector**: Vector storage for chunk embeddings.
- **Graph DB**: e.g., Neo4j or similar for nodes/relations.
- **File Parsers**: `textract` for parsing multiple file formats (`.pdf`, `.docx`, `.txt`, `.pptx`, `.csv`, etc.).

## Notes
- Ensure databases and API keys are configured before running the tool.
- You can choose to store the embeddings locally if needed.
- There is a "workflow_diagram.html" file in this directory which explains the RAG pipeline visually. 