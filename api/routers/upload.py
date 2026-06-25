# api/routers/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.voice_proc import process_voice_sample
from db.mongodb import uploads_collection
import uuid

router = APIRouter()

@router.post("/upload-sample")
async def upload_sample(file: UploadFile = File(...)):
    """
    Upload a voice sample or reference audio.
    Processes the audio (stem separation, transcription, voice embedding).
    Returns audio_id and processing results.
    """
    # Validate file type
    allowed_extensions = [".wav", ".mp3", ".flac", ".m4a"]
    if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
        raise HTTPException(status_code=400, detail="Invalid file format")
    
    # Validate file size (10MB max)
    file_size = 0
    async for chunk in file.file:
        file_size += len(chunk)
        if file_size > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    # Reset file pointer
    await file.seek(0)
    
    # Generate audio_id
    audio_id = str(uuid.uuid4())
    
    # Process the audio
    try:
        result = await process_voice_sample(file, audio_id)
        
        # Save to MongoDB
        upload_doc = {
            "audio_id": audio_id,
            "filename": file.filename,
            "transcript": result.get("transcript"),
            "duration": result.get("duration"),
            "file_path": result.get("file_path"),
            "voice_embedding": result.get("voice_embedding"),
            "created_at": result.get("created_at"),
        }
        await uploads_collection.insert_one(upload_doc)
        
        return {
            "audio_id": audio_id,
            "transcript": result.get("transcript"),
            "duration": result.get("duration"),
            "status": "processed",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
