# api/tasks/celery_tasks.py
from celery import Celery
import os
from datetime import datetime
from pymongo import MongoClient
from services.lyrics_gen import generate_lyrics
from services.music_gen import generate_music
from services.mastering import master_audio
from services.cover_art import generate_cover_art
import tempfile
import uuid

# Celery configuration
celery_app = Celery(
    "studio_ai",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

def get_mongo_client():
    """Get synchronous MongoDB client for Celery tasks"""
    mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    return MongoClient(mongo_url)

@celery_app.task(bind=True)
def generate_song_task(self, job_id, request_data):
    """
    Celery task for music generation pipeline:
    1. Generate lyrics (if not provided)
    2. Generate audio
    3. Master audio
    4. Generate cover art
    5. Save to MongoDB
    """
    import asyncio
    
    client = get_mongo_client()
    db = client["studio_ai"]
    jobs_collection = db["jobs"]
    songs_collection = db["songs"]
    
    try:
        # Update status: generating_lyrics
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "generating_lyrics",
                    "progress_percent": 10,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # Generate lyrics if not provided
        lyrics = request_data.get("lyrics")
        if not lyrics:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    generate_lyrics(
                        theme=request_data.get("prompt", ""),
                        genre=request_data.get("style_tags", ["pop"])[0] if request_data.get("style_tags") else "pop",
                        mood="energetic"
                    )
                )
                lyrics = result.get("lyrics", "")
            finally:
                loop.close()
        
        # Update status: generating_audio
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "generating_audio",
                    "progress_percent": 30,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # Generate audio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            audio_result = loop.run_until_complete(generate_music(request_data))
        finally:
            loop.close()
        
        # Update status: mastering
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "mastering",
                    "progress_percent": 60,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # Master audio
        uploads_dir = "uploads/audio"
        os.makedirs(uploads_dir, exist_ok=True)
        wav_path = os.path.join(uploads_dir, f"{job_id}.wav")
        flac_path = os.path.join(uploads_dir, f"{job_id}.flac")
        mp3_path = os.path.join(uploads_dir, f"{job_id}.mp3")
        
        # Placeholder audio file for testing - generate a simple tone/beep
        import soundfile as sf
        import numpy as np
        # Create audio with a simple melody for testing
        sample_rate = 44100
        duration = request_data.get("duration_seconds", 180)
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Generate a simple melody using sine waves
        frequencies = [440, 523.25, 659.25, 783.99, 523.25, 659.25, 783.99, 880]  # A4, C5, E5, G5, C5, E5, G5, A5
        audio = np.zeros((len(t), 2))
        
        notes_per_second = 2
        samples_per_note = int(sample_rate / notes_per_second)
        
        for i, freq in enumerate(frequencies):
            start_sample = i * samples_per_note
            end_sample = min(start_sample + samples_per_note, len(t))
            if start_sample < len(t):
                note_t = t[start_sample:end_sample]
                # Add sine wave with fade in/out to avoid clicks
                envelope = np.ones_like(note_t)
                fade_len = int(0.01 * sample_rate)  # 10ms fade
                if len(envelope) > 2 * fade_len:
                    envelope[:fade_len] = np.linspace(0, 1, fade_len)
                    envelope[-fade_len:] = np.linspace(1, 0, fade_len)
                
                tone = 0.3 * np.sin(2 * np.pi * freq * note_t) * envelope
                audio[start_sample:end_sample, 0] += tone
                audio[start_sample:end_sample, 1] += tone
        
        # Normalize to prevent clipping
        audio = audio / np.max(np.abs(audio)) * 0.8
        sf.write(wav_path, audio, sample_rate)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            mastering_result = loop.run_until_complete(
                master_audio(wav_path, wav_path, flac_path, mp3_path)
            )
        finally:
            loop.close()
        
        # Update status: generating_cover
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "generating_cover",
                    "progress_percent": 80,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # Generate cover art
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            cover_result = loop.run_until_complete(
                generate_cover_art(
                    prompt=request_data.get("prompt", ""),
                    song_title=request_data.get("title", "Generated Song"),
                    style_tags=request_data.get("style_tags", [])
                )
            )
        finally:
            loop.close()
        
        # Update status: saving
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "saving",
                    "progress_percent": 90,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # Save song document to MongoDB
        song_doc = {
            "user_id": "default_user",
            "title": request_data.get("title", "Generated Song"),
            "prompt": request_data.get("prompt", ""),
            "lyrics": lyrics,
            "style_tags": request_data.get("style_tags", []),
            "duration_seconds": request_data.get("duration_seconds", 180),
            "loudness_lufs": mastering_result.get("loudness_lufs", -14.0),
            "true_peak_dbtp": mastering_result.get("true_peak_dbtp", -1.0),
            "sample_rate": mastering_result.get("sample_rate", 44100),
            "bit_depth": mastering_result.get("bit_depth", 24),
            "file_path_wav": f"/uploads/audio/{job_id}.wav",
            "file_path_flac": f"/uploads/audio/{job_id}.flac",
            "file_path_mp3": f"/uploads/audio/{job_id}.mp3",
            "cover_art_path": cover_result.get("path", ""),
            "model_used": audio_result.get("model_used", "unknown"),
            "status": "done",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        
        song_result = songs_collection.insert_one(song_doc)
        song_id = song_result.inserted_id
        
        # Update job with song_id
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "song_id": song_id,
                    "status": "done",
                    "progress_percent": 100,
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        
        # No cleanup needed - files are in permanent uploads directory
        
        client.close()
        
        return {"status": "done", "song_id": str(song_id)}
        
    except Exception as e:
        # Update job with error
        jobs_collection.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "status": "failed",
                    "error_message": str(e),
                    "updated_at": datetime.utcnow(),
                }
            }
        )
        client.close()
        raise e
