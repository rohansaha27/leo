# RAG Agent API Documentation

## Overview

The RAG Agent provides a REST API built with FastAPI for programmatic access to the knowledge base. This allows integration with other applications, services, or automation workflows.

## Quick Start

### 1. Install Dependencies
```bash
uv sync
```

### 2. Start the API Server
```bash
# Development mode with auto-reload
uv run uvicorn app.agent:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Access Interactive Documentation
- Swagger UI: `http://localhost:8000/docs`


## API Endpoints

### API information 
**GET** `/`
Root endpoint providing API information.

### Health Check
**GET** `/health`
Check if the API and agent are ready.


### Query Knowledge Base
**POST** `/query`


## Error Handling

All endpoints return standard HTTP status codes:

- **200**: Success
- **400**: Bad Request (invalid parameters)
- **500**: Internal Server Error
- **503**: Service Unavailable (agent not initialized)

### PowerShell Example
```powershell
# Query the knowledge base
$body = @{
    query = "What is in the knowledge base?"
    include_steps = $false
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:8000/query" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

Write-Host $response.answer
```


## Monitoring

### Health Checks
```bash
# Simple health check
curl http://localhost:8000/health

# With monitoring tools
curl -f http://localhost:8000/health || exit 1
```
