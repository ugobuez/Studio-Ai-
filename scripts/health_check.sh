#!/bin/bash
# scripts/health_check.sh

echo "=== Studio AI Health Check ==="

# Check API
echo "Checking API (http://localhost:4300/api/health)..."
curl -s http://localhost:4300/api/health | python3 -m json.tool || echo "API not responding"

# Check MongoDB
echo ""
echo "Checking MongoDB (localhost:27017)..."
docker exec studio-ai-mongo-1 mongosh --eval "db.adminCommand('ping')" || echo "MongoDB not responding"

# Check Redis
echo ""
echo "Checking Redis (localhost:6379)..."
docker exec studio-ai-redis-1 redis-cli ping || echo "Redis not responding"

# Check MinIO
echo ""
echo "Checking MinIO (localhost:9000)..."
curl -s http://localhost:9000/minio/health/live || echo "MinIO not responding"

# Check Ollama
echo ""
echo "Checking Ollama (localhost:11434)..."
curl -s http://localhost:11434/api/tags | python3 -m json.tool || echo "Ollama not responding"

echo ""
echo "=== Health Check Complete ==="
