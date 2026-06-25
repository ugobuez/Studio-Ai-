#!/bin/bash
# scripts/setup.sh

echo "=== Studio AI Setup ==="

# 1. Check prerequisites
echo "Checking prerequisites..."
python3 --version || { echo "Python 3.10+ required"; exit 1; }
node --version    || { echo "Node 18+ required"; exit 1; }
docker --version  || { echo "Docker required"; exit 1; }
ffmpeg -version   || { echo "ffmpeg required: sudo apt install ffmpeg"; exit 1; }

echo "✓ Prerequisites check passed"

# 2. Python dependencies
echo "Installing Python dependencies..."
cd api
pip install -r requirements.txt 2>&1 | tee logs/pip_install.log
echo "Check logs/pip_install.log for any errors"

# 3. Create logs directory
mkdir -p logs

# 4. Check Ollama
echo "Checking Ollama..."
curl -s http://localhost:11434/api/tags > /dev/null 2>&1
if [ $? -ne 0 ]; then
  echo "WARNING: Ollama not running. Start it with: ollama serve"
  echo "Then run: ollama pull llama3"
else
  echo "✓ Ollama is running"
  ollama pull llama3 2>/dev/null || echo "llama3 already installed or pull failed"
fi

# 5. Start Docker services
echo "Starting Docker services..."
cd ..
docker-compose up -d mongo redis minio
sleep 5

# 6. Create MinIO bucket
echo "Creating MinIO bucket..."
docker-compose exec -T minio mc alias set local http://localhost:9000 studioai password123
docker-compose exec -T minio mc mb local/studio-ai-audio 2>/dev/null || echo "Bucket may already exist"

# 7. Frontend
echo "Installing frontend dependencies..."
cd client
npm install

cd ..

echo ""
echo "=== Studio AI Ready ==="
echo "  Frontend:      http://localhost:3000"
echo "  Backend API:   http://localhost:4300"
echo "  API Docs:      http://localhost:4300/docs"
echo "  MongoDB UI:    http://localhost:8081"
echo "  MinIO Console: http://localhost:9001"
echo "  Queue Monitor: http://localhost:5555"
echo ""
echo "To start all services:"
echo "  docker-compose up"
echo ""
echo "To start backend only (for development):"
echo "  cd api && python main.py"
echo ""
echo "To start frontend only (for development):"
echo "  cd client && npm start"
