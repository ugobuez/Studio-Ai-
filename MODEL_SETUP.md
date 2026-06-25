# Music Generation Model Setup Guide

This guide explains how to install and configure the music generation models for Studio AI.

## Supported Models

Studio AI supports the following music generation models (in fallback order):
1. **HeartMuLa** (Primary) - Best quality, released January 2026
2. **YuE** (Fallback 1) - Proven, large community
3. **ACE-Step 1.5** (Fallback 2) - Fast inference
4. **MusicGen Large** (Fallback 3) - Instrumentals only

## Option 1: MusicGen (Easiest - Recommended for Testing)

MusicGen by Meta is the easiest to install and works well for testing.

### Prerequisites
```bash
cd /Users/ugochukwumeshach/Desktop/Studio\ Ai/api
source venv/bin/activate
pip install audiocraft transformers torch
```

### Download Model
```bash
# The model will be downloaded automatically on first use
# Or download manually:
python -c "from transformers import AutoModelForCausalLM; AutoModelForCausalLM.from_pretrained('facebook/musicgen-large')"
```

### Configure in Code
Update `api/services/music_gen.py` to use MusicGen:

```python
async def generate_music_with_musicgen(request_data):
    """Generate music using Meta's MusicGen"""
    from transformers import AutoModelForCausalLM, AutoProcessor
    import torch
    import scipy.io.wavfile as wavfile
    import tempfile
    
    # Load model (cached locally after first download)
    model = AutoModelForCausalLM.from_pretrained("facebook/musicgen-large")
    processor = AutoProcessor.from_pretrained("facebook/musicgen-large")
    
    # Prepare input
    prompt = request_data.get("prompt", "")
    lyrics = request_data.get("lyrics", "")
    
    # Generate
    inputs = processor(
        text=[prompt],
        padding=True,
        return_tensors="pt",
    )
    
    with torch.no_grad():
        audio_values = model.generate(**inputs, max_new_tokens=500)
    
    # Save to temp file
    sample_rate = model.config.audio_encoder.sampling_rate
    audio = audio_values[0, 0].cpu().numpy()
    
    temp_path = tempfile.mktemp(suffix=".wav")
    wavfile.write(temp_path, sample_rate, audio)
    
    return {
        "audio_path": temp_path,
        "model_used": "musicgen-large",
        "duration": len(audio) / sample_rate
    }
```

## Option 2: HeartMuLa (Best Quality)

HeartMuLa is the recommended primary model for production use.

### Prerequisites
```bash
cd /Users/ugochukwumeshach/Desktop/Studio\ Ai/api
source venv/bin/activate
pip install heartlib
```

### Download Model
```bash
# Clone the HeartMuLa repository
git clone https://github.com/heartlib/heartlib.git
cd heartlib

# Download pretrained models
python scripts/download_models.py
```

### Configure in Code
Update `api/services/music_gen.py` to use HeartMuLa:

```python
async def generate_music_with_heartmula(request_data):
    """Generate music using HeartMuLa"""
    from heartlib import HeartMuLa
    import torch
    
    # Load model
    model = HeartMuLa.from_pretrained("heartlib/heartmula-large")
    
    # Generate
    prompt = request_data.get("prompt", "")
    lyrics = request_data.get("lyrics", "")
    style_tags = request_data.get("style_tags", [])
    
    audio = model.generate(
        prompt=prompt,
        lyrics=lyrics,
        style=style_tags[0] if style_tags else "pop",
        duration=request_data.get("duration_seconds", 180)
    )
    
    # Save to temp file
    temp_path = tempfile.mktemp(suffix=".wav")
    audio.save(temp_path)
    
    return {
        "audio_path": temp_path,
        "model_used": "heartmula",
        "duration": audio.duration
    }
```

## Option 3: YuE (Proven Alternative)

YuE is a well-tested alternative with good community support.

### Prerequisites
```bash
cd /Users/ugochukwumeshach/Desktop/Studio\ Ai/api
source venv/bin/activate
pip install yue-music
```

### Download Model
```bash
python -c "from yue import YuEModel; YuEModel.from_pretrained('yue/yue-large')"
```

## Option 4: ACE-Step 1.5 (Fast Inference)

ACE-Step is optimized for faster generation.

### Prerequisites
```bash
cd /Users/ugochukwumeshach/Desktop/Studio\ Ai/api
source venv/bin/activate
pip install ace-step
```

### Download Model
```bash
python -c "from ace import ACEModel; ACEModel.from_pretrained('ace/ace-step-1.5')"
```

## GPU Requirements

- **MusicGen Large**: ~8GB VRAM
- **HeartMuLa**: ~12GB VRAM
- **YuE**: ~10GB VRAM
- **ACE-Step**: ~6GB VRAM

For CPU-only inference, generation will be significantly slower (5-10x).

## Testing Your Installation

After installing a model, test it:

```python
# test_model.py
import asyncio
from services.music_gen import generate_music

async def test():
    result = await generate_music({
        "prompt": "A happy pop song",
        "lyrics": "Test lyrics",
        "style_tags": ["pop"],
        "duration_seconds": 30
    })
    print(f"Generated: {result}")

asyncio.run(test())
```

## Troubleshooting

### Out of Memory Errors
- Reduce the model size (use "medium" or "small" variants)
- Reduce the generation duration
- Close other GPU-intensive applications

### Slow Generation
- Ensure you're using GPU acceleration
- Check CUDA/ROCm installation
- Use a smaller model for testing

### Model Download Fails
- Check your internet connection
- Try using a mirror or VPN
- Download manually and place in cache directory

## Production Deployment

For production:
1. Pre-download models to avoid cold-start delays
2. Use model quantization for faster inference
3. Implement model caching in memory
4. Add health checks for model availability
5. Monitor GPU utilization and memory usage
