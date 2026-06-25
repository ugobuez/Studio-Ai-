# api/services/voice_proc.py
import os
import tempfile
import subprocess
from config import ALLOWED_AUDIO_FORMATS

async def process_voice_sample(file, audio_id):
    """
    Process uploaded voice sample:
    1. Convert to WAV 16kHz mono
    2. Optional stem separation (demucs)
    3. Optional transcription (whisper)
    4. Generate voice embedding (resemblyzer)
    """
    # Create temp directory for processing
    temp_dir = tempfile.mkdtemp()
    
    # Save uploaded file
    input_path = os.path.join(temp_dir, f"{audio_id}_input{get_file_extension(file.filename)}")
    with open(input_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Convert to WAV 16kHz mono using ffmpeg
    wav_path = os.path.join(temp_dir, f"{audio_id}_processed.wav")
    try:
        subprocess.run([
            "ffmpeg", "-i", input_path,
            "-ar", "16000",
            "-ac", "1",
            "-y",
            wav_path
        ], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        raise Exception(f"FFmpeg conversion failed: {e.stderr.decode()}")
    
    # Get duration
    try:
        import soundfile as sf
        audio, sr = sf.read(wav_path)
        duration = len(audio) / sr
    except Exception:
        duration = 0
    
    # Transcribe using whisper (optional)
    transcript = None
    # Whisper not installed, skip for now
    # try:
    #     import whisper
    #     model = whisper.load_model("tiny")
    #     result = model.transcribe(wav_path)
    #     transcript = result["text"]
    # except ImportError:
    #     pass
    # except Exception as e:
    #     print(f"Whisper transcription failed: {e}")
    
    # Generate voice embedding (optional)
    voice_embedding = None
    # Resemblyzer not installed, skip for now
    # try:
    #     from resemblyzer import VoiceEncoder, preprocess_wav
    #     encoder = VoiceEncoder()
    #     wav = preprocess_wav(wav_path)
    #     voice_embedding = encoder.embed_utterance(wav).tolist()
    # except ImportError:
    #     pass
    # except Exception as e:
    #     print(f"Voice embedding failed: {e}")
    
    # Move to permanent storage
    from datetime import datetime
    permanent_dir = "uploads"
    os.makedirs(permanent_dir, exist_ok=True)
    permanent_path = os.path.join(permanent_dir, f"{audio_id}.wav")
    os.rename(wav_path, permanent_path)
    
    # Cleanup temp dir
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)
    
    return {
        "file_path": permanent_path,
        "transcript": transcript,
        "duration": duration,
        "voice_embedding": voice_embedding,
        "created_at": datetime.utcnow(),
    }

def get_file_extension(filename):
    """Get file extension from filename"""
    for ext in ALLOWED_AUDIO_FORMATS:
        if filename.lower().endswith(ext):
            return ext
    return ".wav"
