# Studio AI

Production-grade AI Music Generator - Comparable to Suno & Udio - 100% Free Stack

## Overview

Studio AI is a full-stack web application that lets users generate complete songs (vocals + instrumentals) from text prompts and style tags. It uses entirely free and open-source technologies with no paid APIs.

## Features

- **AI Music Generation**: Generate full songs with vocals using HeartMuLa, YuE, or ACE-Step models
- **Lyrics Generation**: Automatic lyrics generation via Ollama (llama3)
- **Voice Conditioning**: Upload voice samples for style transfer
- **Audio Mastering**: Professional-grade mastering to distribution standards
- **Multi-Format Export**: WAV 24-bit, FLAC, MP3 320kbps, Stems ZIP
- **Distribution Ready**: Meets Apple Music, Spotify, YouTube, and DSP standards
- **Cover Art Generation**: AI-generated album art via Pollinations.ai

## Technology Stack

### Frontend
- **React 18** (Create React App) - JavaScript only
- **Bootstrap 5** - UI components
- **Zustand** - State management
- **WaveSurfer.js** - Waveform visualization
- **React Router** - Navigation

### Backend
- **FastAPI** (Python) - REST API on port 4300
- **MongoDB** - Database (Motor async driver)
- **Celery + Redis** - Job queue
- **MinIO** - S3-compatible object storage
- **Ollama** - Local LLM for lyrics generation

### Audio Processing
- **pedalboard** (Spotify) - Audio effects
- **pyloudnorm** - EBU R128 loudness normalization
- **soxr** - Sample rate conversion
- **demucs** - Stem separation
- **whisper** - Transcription
- **resemblyzer** - Voice embeddings

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker
- ffmpeg
- Ollama (optional, for lyrics generation)

### Setup

1. Clone the repository
2. Run the setup script:
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

3. Start all services with Docker:
```bash
docker-compose up
```

4. Or run services individually for development:

**Backend:**
```bash
cd api
python main.py
```

**Frontend:**
```bash
cd client
npm start
```

**Celery Worker:**
```bash
cd api
celery -A tasks.celery_tasks worker --loglevel=info
```

### Access Points

- Frontend: http://localhost:3000
- Backend API: http://localhost:4300
- API Documentation: http://localhost:4300/docs
- MongoDB UI: http://localhost:8081
- MinIO Console: http://localhost:9001
- Celery Monitor: http://localhost:5555

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed technology decisions and system design.

## Project Structure

```
studio-ai/
├── client/              # React frontend
│   ├── src/
│   │   ├── components/ # React components
│   │   ├── pages/       # Page components
│   │   ├── hooks/       # Custom hooks
│   │   ├── store/       # Zustand store
│   │   ├── api/         # API client
│   │   └── styles/      # CSS styles
│   └── package.json
├── api/                 # FastAPI backend
│   ├── routers/         # API routes
│   ├── services/        # Business logic
│   ├── db/              # Database connections
│   ├── models/          # Pydantic schemas
│   ├── tasks/           # Celery tasks
│   └── main.py
├── docker/              # Docker configurations
├── scripts/             # Setup and utility scripts
├── models/              # Downloaded music models
├── uploads/             # Temporary storage
└── README.md
```

## API Endpoints

### Health
- `GET /api/health` - System health check

### Generation
- `POST /api/generate` - Queue a music generation job
- `GET /api/jobs/{job_id}` - Get job status
- `GET /api/jobs/{job_id}/stream` - SSE stream for real-time updates

### Lyrics
- `POST /api/lyrics` - Generate lyrics

### Upload
- `POST /api/upload-sample` - Upload voice sample

### Export
- `POST /api/export` - Export song in specified format

## Distribution Standards

Default export specs:
- Loudness: -14 LUFS (EBU R128)
- True Peak: -1.0 dBTP
- Sample Rate: 44.1 kHz
- Bit Depth: 24-bit
- Format: WAV (primary), FLAC, MP3 320kbps

Platform-specific targets:
- Apple Music: -16 LUFS, FLAC 24-bit
- Spotify: -14 LUFS, WAV/FLAC 24-bit
- YouTube: -14 LUFS, WAV 24-bit, 48 kHz
- Tidal: -14 LUFS, FLAC 24-bit

## Environment Variables

Backend (.env):
```
PORT=4300
MONGO_URL=mongodb://localhost:27017
REDIS_URL=redis://localhost:6379/0
MINIO_URL=localhost:9000
MINIO_ACCESS_KEY=studioai
MINIO_SECRET_KEY=password123
OLLAMA_URL=http://localhost:11434
JWT_SECRET=your_secret_here
CORS_ORIGINS=http://localhost:3000
```

Frontend:
```
REACT_APP_API_URL=http://localhost:4300
```

## Development

### Adding New Music Models

1. Add model to `MUSIC_MODELS` in `api/config.py`
2. Implement model runner in `api/services/music_gen.py`
3. Update fallback chain in `generate_music()`

### Adding New Audio Effects

1. Add effect to mastering chain in `api/services/mastering.py`
2. Test with various audio formats
3. Update distribution standards if needed

## Troubleshooting

### Ollama Not Running
```bash
ollama serve
ollama pull llama3
```

### MongoDB Connection Failed
```bash
docker-compose up -d mongo
```

### Redis Connection Failed
```bash
docker-compose up -d redis
```

### MinIO Bucket Not Found
```bash
docker-compose exec minio mc mb local/studio-ai-audio
```

## License

This project uses open-source technologies. See individual package licenses for details.

## Contributing

Contributions are welcome! Please read the architecture documentation before making changes.

## Acknowledgments

- HeartMuLa team for the music generation model
- Spotify for Pedalboard audio effects library
- Meta for Demucs stem separation
- OpenAI for Whisper transcription
- All open-source contributors
