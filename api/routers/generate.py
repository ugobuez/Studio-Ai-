# api/routers/generate.py
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime

from db.mongodb import jobs_collection
from tasks.celery_tasks import generate_song_task

router = APIRouter()

class GenerateRequest(BaseModel):
    prompt: str
    lyrics: Optional[str] = None
    style_tags: List[str] = []
    duration_seconds: int = 180
    reference_audio_id: Optional[str] = None
    seed: Optional[int] = None

class GenerateResponse(BaseModel):
    job_id: str
    status: str
    message: str

@router.post("/generate", response_model=GenerateResponse)
async def generate_song(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Queue a music generation job.
    Returns a job_id for polling status.
    """
    job_id = str(uuid.uuid4())
    
    # Create job document in MongoDB
    job_doc = {
        "job_id": job_id,
        "song_id": None,
        "status": "queued",
        "progress_percent": 0,
        "error_message": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "request_data": request.dict(),
    }
    
    await jobs_collection.insert_one(job_doc)
    
    # Queue Celery task
    generate_song_task.delay(job_id, request.dict())
    
    return GenerateResponse(
        job_id=job_id,
        status="queued",
        message="Generation queued. Poll /api/jobs/{job_id} for updates."
    )
