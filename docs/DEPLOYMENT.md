# Deployment Guide

## Local Testing

### 1. Build and start all services
```bash
docker-compose build
docker-compose up -d
```

### 2. Check service health
```bash
docker-compose ps
```

### 3. View agent logs
```bash
docker-compose logs -f agent
```

### 4. Test the API
```bash
curl http://localhost:8000/health
```

### 5. Stop services
```bash
docker-compose down
```

## Azure VM Deployment

### Prerequisites
- Azure VM with Docker and Docker Compose installed
- Azure Container Registry (optional, for private registry)
- SSH access to the VM

### Method 1: Direct Deploy (Simple)

#### On Local Machine
```bash
# Create deployment package
tar -czf leo-deploy.tar.gz docker-compose.yaml Dockerfile app/ .dockerignore

# Copy to Azure VM
scp leo-deploy.tar.gz azureuser@<VM_IP>:~/
scp .env azureuser@<VM_IP>:~/
```

#### On Azure VM
```bash
# Extract files
tar -xzf leo-deploy.tar.gz

# Build and start services
docker-compose build
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f agent
```


### Network Configuration

Ensure these ports are open in Azure VM's Network Security Group:
- **8000** - RAG Agent API
- **7474** - Neo4j HTTP
- **7687** - Neo4j Bolt
- **19530** - Milvus
- **8001** - Attu (Milvus UI)

### Security Recommendations

1. **Use Azure Key Vault** for sensitive credentials
2. **Update .env** with production values before deployment
3. **Restrict NSG rules** to specific IP addresses
4. **Enable HTTPS** with reverse proxy (nginx/traefik)
5. **Change default passwords** in docker-compose.yaml

### Monitoring

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f agent
docker-compose logs -f neo4j
docker-compose logs -f milvus

# Check resource usage
docker stats
```

### Backup

```bash
# Backup Neo4j data
docker-compose exec neo4j neo4j-admin backup --backup-dir=/backups

# Backup Milvus data (volumes)
docker run --rm -v leo_milvus_data:/data -v $(pwd):/backup ubuntu tar czf /backup/milvus-backup.tar.gz /data
```

### Updates

```bash
# Pull latest code
git pull

# Rebuild and restart agent
docker-compose build agent
docker-compose up -d agent

# Or rebuild all services
docker-compose build
docker-compose up -d
```

## Accessing Services

Once deployed:
- **Agent API**: `http://<VM_IP>:8000/docs`
- **Neo4j Browser**: `http://<VM_IP>:7474`
- **Attu (Milvus UI)**: `http://<VM_IP>:8001`
