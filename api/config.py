# api/config.py
import os

# ─── Server Config ─────────────────────────────────────────────────────────────
PORT = int(os.getenv("PORT", 4300))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# ─── Database Config ───────────────────────────────────────────────────────────
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# ─── Object Storage (MinIO) ────────────────────────────────────────────────────
MINIO_URL = os.getenv("MINIO_URL", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "studioai")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "password123")
MINIO_BUCKET = "studio-ai-audio"
MINIO_SECURE = False  # True for HTTPS in production

# ─── LLM Config (Ollama) ───────────────────────────────────────────────────────
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# ─── Auth Config ───────────────────────────────────────────────────────────────
JWT_SECRET = os.getenv("JWT_SECRET", "change_this_in_production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# ─── Music Generation Models ────────────────────────────────────────────────────
MUSIC_MODELS = [
    "heartmula",        # Primary - best quality 2026
    "yue",             # Fallback 1 - proven, large community
    "ace-step",        # Fallback 2 - fast inference
    "musicgen-large",  # Fallback 3 - instrumentals only
]

MODEL_CONFIG = {
    "heartmula":        { "type": "full-song", "requires_vocals": True },
    "yue":             { "type": "full-song", "requires_vocals": True },
    "ace-step":        { "type": "full-song", "requires_vocals": True },
    "musicgen-large":  { "type": "instrumental", "requires_vocals": False },
}

# ─── Audio Processing Config ───────────────────────────────────────────────────
TARGET_LOUDNESS_LUFS = -14.0
TARGET_TRUE_PEAK_DBTP = -1.0
SAMPLE_RATE = 44100
BIT_DEPTH = 24

# ─── Upload Config ─────────────────────────────────────────────────────────────
MAX_UPLOAD_SIZE_MB = 10
MAX_UPLOAD_DURATION_MINUTES = 8
ALLOWED_AUDIO_FORMATS = [".wav", ".mp3", ".flac", ".m4a"]

# ─── Cover Art Config ─────────────────────────────────────────────────────────
COVER_ART_SIZE = 3000  # 3000x3000 for DSP compliance
COVER_ART_FORMAT = "PNG"
POLLINATIONS_API_URL = "https://image.pollinations.ai/prompt/"
