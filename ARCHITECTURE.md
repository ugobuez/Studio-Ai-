# Studio AI Architecture Decisions

## Phase 0: Technology Selection (June 2026)

### 1. Core Music Generation Model

**Selected: HeartMuLa (Primary) → YuE (Fallback 1) → ACE-Step 1.5 (Fallback 2)**

**Rationale:**
- **HeartMuLa** (heartlib/heartlib): Released January 2026, Apache 2.0 licensed. Most comprehensive ecosystem including:
  - HeartMuLa: LLM-based song generation with multi-condition support (lyrics, style, reference audio)
  - HeartCodec: 12.5Hz high-fidelity codec tokenizer
  - HeartTranscriptor: Whisper-based lyrics transcription
  - HeartCLAP: Audio-text alignment for cross-modal retrieval
  - Claims Suno-level quality with academic-scale resources
  - 4.4K GitHub stars, active development (last update March 2026)
  - Supports up to 6-minute songs with fine-grained section control

- **YuE** (multimodal-art-projection/YuE): 6.2K stars, Apache 2.0, last updated June 2025
  - First open-source lyrics-to-song model matching commercial systems
  - Based on LLaMA2 architecture, trained on trillions of tokens
  - Supports multilingual lyrics and style transfer
  - Strong alternative if HeartMuLa has issues

- **ACE-Step 1.5**: Released January 2026, XL series with 4B DiT decoder
  - Very new, less community adoption than YuE
  - Good vocal quality and lyric alignment
  - Requires ≥12GB VRAM (with offload)

**Fallback Chain:**
1. HeartMuLa-oss-3B (default, best quality)
2. YuE (proven, larger community)
3. ACE-Step 1.5 XL-turbo (faster inference)
4. MusicGen Large (instrumentals only, pair with Bark TTS for vocals)

---

### 2. Lyrics / Song Structure Generator

**Selected: Ollama with llama3 (Primary) → mistral (Fallback)**

**Rationale:**
- Ollama runs locally, zero API costs
- llama3 is the default model, well-maintained
- mistral available as lighter alternative
- System prompt will enforce structured output with [Verse], [Chorus], [Bridge], [Outro] tags
- Auto-detection: Check `/api/tags` endpoint, pull llama3 if nothing installed

---

### 3. Audio Post-Processing / Mastering

**Selected Stack (All Required):**

| Tool | Purpose | Status |
|------|---------|--------|
| **pedalboard** (Spotify) | EQ, compression, limiting, reverb, stereo widening | ✅ Active (v0.9.23, May 2026) |
| **pyloudnorm** | EBU R128 loudness normalization to -14 LUFS | ✅ Stable, widely used |
| **soxr** | High-quality sample rate conversion to 44.1 kHz | ✅ Industry standard |
| **soundfile** | WAV/FLAC read/write | ✅ Standard library |
| **librosa** | BPM detection, mel-spectrograms, audio analysis | ✅ Mature, well-documented |

**Rationale:**
- pedalboard is production-tested at Spotify (AI DJ, Voice Translation)
- 300x faster than pySoX for transforms, 4x faster than librosa.load
- Supports VST3/Audio Unit plugins for extensibility
- pyloudnorm implements ITU-R BS.1770-4 (EBU R128) standard
- soxr provides high-quality resampling (better than librosa.resample)

---

### 4. Voice/Sample Upload Processing

**Selected Stack:**

| Tool | Purpose | Fallback |
|------|---------|----------|
| **demucs** (adefossez fork) | Stem separation (vocals, drums, bass, other) | spleeter |
| **whisper** (openai/whisper) | Transcribe uploaded vocals to lyrics | faster-whisper (CPU) |
| **resemblyzer** | Voice embedding for conditioning | speechbrain/speaker-embeddings |

**Rationale:**
- demucs v4 (htdemucs model) is state-of-the-art for music source separation
- Original Meta repo archived, but adefossez fork maintained (last update May 2026)
- Supports 6-stem separation: drums, bass, vocals, other, guitar, piano
- whisper is robust transcription with multiple model sizes (tiny to large-v3)
- resemblyzer creates 256-dim voice embeddings for speaker similarity

**Dependency Swap Rules:**
- demucs fails → try spleeter → log in DEPENDENCY_SWAPS.md
- whisper CUDA OOM → retry with whisper-tiny CPU → log swap
- resemblyzer fails → use speechbrain → log swap

---

### 5. Cover Art Generation

**Selected Chain:**

1. **Pollinations.ai free API** (Primary)
   - URL: `https://image.pollinations.ai/prompt/{encoded_prompt}`
   - Zero cost, no API key required
   - Generates 1024x1024 images

2. **Local Stable Diffusion** (Fallback, if GPU available)
   - AUTOMATIC1111 WebUI
   - Requires 8GB+ VRAM
   - Higher quality, slower

3. **Pillow gradient fallback** (Last resort)
   - Generate gradient background with song title text
   - 3000x3000 PNG for DSP compliance

---

## Database & Storage

**MongoDB** (via Motor async driver)
- Document-based storage fits song/job models well
- Motor provides async I/O for FastAPI
- Free tier available on MongoDB Atlas (512MB)

**MinIO** (S3-compatible local storage)
- Self-hosted, zero cloud costs
- Docker deployment
- Stores audio files (WAV, FLAC, MP3) and cover art
- Bucket: `studio-ai-audio`

---

## Job Queue

**Celery + Redis**
- Celery for async task processing (music generation, mastering)
- Redis as message broker
- Flower for monitoring (port 5555)
- Single worker with concurrency=1 (music models are GPU-heavy)

---

## Authentication

**JWT + bcrypt**
- Self-hosted, no external auth services
- bcrypt for password hashing
- JWT tokens stored in localStorage
- FastAPI `Depends` for route protection

---

## Frontend Stack

**React 18 (Create React App)**
- JavaScript only (NO TypeScript)
- Bootstrap 5 for UI components
- Zustand for state management (plain JS)
- WaveSurfer.js for waveform visualization
- react-router-dom for navigation
- react-dropzone for file uploads
- react-toastify for notifications

**Styling:**
- Custom gradient theme (gradient.css)
- Glassmorphism cards with backdrop-filter
- Animated gradient background
- Responsive Bootstrap grid

---

## Distribution Standards

**Default Export Specs:**
- Loudness: -14 LUFS (EBU R128)
- True Peak: -1.0 dBTP
- Sample Rate: 44.1 kHz
- Bit Depth: 24-bit
- Format: WAV (primary), FLAC (Apple Music), MP3 320kbps (compatibility)

**Platform-Specific Targets:**
- Apple Music: -16 LUFS, FLAC 24-bit
- Spotify: -14 LUFS, WAV/FLAC 24-bit
- YouTube: -14 LUFS, WAV 24-bit, 48 kHz
- Tidal: -14 LUFS, FLAC 24-bit
- DistroKid: -14 LUFS, WAV 24-bit min

**Metadata (mutagen):**
- TIT2 (title), TPE1 (artist), TALB (album)
- TCON (genre), TDRC (year), TBPM (bpm)
- APIC (cover art, 3000x3000 JPEG)
- TLAN (language), COMM (comment)
- TKEY (musical key, if detected)

---

## Port Configuration

| Service | Port | Purpose |
|---------|------|---------|
| Frontend (CRA) | 3000 | React dev server |
| Backend (FastAPI) | 4300 | API server |
| MongoDB | 27017 | Database |
| Redis | 6379 | Message broker |
| MinIO | 9000 | Object storage |
| MinIO Console | 9001 | Web UI |
| Flower | 5555 | Celery monitor |
| Mongo Express | 8081 | MongoDB admin UI |

---

## CORS Configuration

**Allowed Origins:**
- `http://localhost:3000` (CRA dev server)
- `http://127.0.0.1:3000`
- `http://localhost:4300` (API)

**Methods:** All (`*`)
**Headers:** All (`*`)
**Credentials:** Enabled

---

## Error Recovery Strategy

**Music Model Fallback:**
```python
MUSIC_MODELS = ["heartmula", "yue", "ace-step", "musicgen-large"]
```
- Try each model in sequence
- Log which model succeeded in MongoDB job document
- Return 500 if all fail with health check URL

**Service Fallbacks:**
- Ollama offline → Return placeholder lyrics with warning toast
- MinIO unavailable → Store locally in `/uploads` directory
- Redis down → Use synchronous processing (no Celery)
- MongoDB down → Log to file, return error to client

---

## Health Check Endpoint

**GET /api/health returns:**
```json
{
  "api": "ok",
  "port": 4300,
  "cors": "enabled",
  "mongodb": "ok",
  "redis": "ok",
  "minio": "ok",
  "ollama": "ok",
  "music_model_active": "heartmula",
  "music_model_fallbacks": ["yue", "ace-step", "musicgen-large"],
  "ffmpeg": "ok",
  "gpu_available": true,
  "vram_gb": 8.0
}
```

---

## File Structure

```
studio-ai/
├── client/              # CRA React app (JavaScript only)
├── api/                 # FastAPI backend (Python)
├── docker/              # Docker configurations
├── scripts/             # Setup and utility scripts
├── models/              # Downloaded music models
├── uploads/             # Temporary upload storage
├── ARCHITECTURE.md      # This file
├── DEPENDENCY_SWAPS.md  # Log of dependency changes
└── README.md            # User documentation
```

---

## Version History

- **v2.0** (June 2026): Initial architecture with HeartMuLa, comprehensive audio processing stack
- All decisions based on research as of June 2026
- Prioritize free, open-source, self-hosted solutions
- Target Suno/Udio-level quality with zero cloud costs
