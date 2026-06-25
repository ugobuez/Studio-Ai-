# api/routers/health.py
from fastapi import APIRouter, HTTPException
import httpx
import os
import subprocess
from config import (
    PORT, MONGO_URL, REDIS_URL, MINIO_URL, OLLAMA_URL,
    MUSIC_MODELS, MODEL_CONFIG
)
from db.mongodb import client

router = APIRouter()

@router.get("/health")
async def health_check():
    """Comprehensive health check for all services"""
    health_status = {
        "api": "ok",
        "port": PORT,
        "cors": "enabled",
    }

    # Check MongoDB
    try:
        await client.admin.command('ping')
        health_status["mongodb"] = "ok"
    except Exception as e:
        health_status["mongodb"] = f"error: {str(e)}"

    # Check Redis
    try:
        async with httpx.AsyncClient() as http_client:
            response = await http_client.get(f"http://{REDIS_URL.replace('redis://', '')}/ping")
            health_status["redis"] = "ok" if response.status_code == 200 else "error"
    except Exception as e:
        health_status["redis"] = f"error: {str(e)}"

    # Check MinIO
    try:
        async with httpx.AsyncClient() as http_client:
            response = await http_client.get(f"http://{MINIO_URL}/minio/health/live")
            health_status["minio"] = "ok" if response.status_code == 200 else "error"
    except Exception as e:
        health_status["minio"] = f"error: {str(e)}"

    # Check Ollama
    try:
        async with httpx.AsyncClient() as http_client:
            response = await http_client.get(f"{OLLAMA_URL}/api/tags")
            health_status["ollama"] = "ok" if response.status_code == 200 else "error"
    except Exception as e:
        health_status["ollama"] = f"error: {str(e)}"

    # Check ffmpeg
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        health_status["ffmpeg"] = "ok"
    except Exception as e:
        health_status["ffmpeg"] = f"error: {str(e)}"

    # Check GPU availability
    try:
        import torch
        health_status["gpu_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            health_status["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2)
        else:
            health_status["vram_gb"] = 0
    except ImportError:
        health_status["gpu_available"] = False
        health_status["vram_gb"] = 0

    # Music model status
    health_status["music_model_active"] = MUSIC_MODELS[0]
    health_status["music_model_fallbacks"] = MUSIC_MODELS[1:]

    return health_status
