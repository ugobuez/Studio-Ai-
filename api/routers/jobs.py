# api/routers/jobs.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
import json
from db.mongodb import jobs_collection, songs_collection

router = APIRouter()

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Get current status of a generation job"""
    job = await jobs_collection.find_one({"job_id": job_id})
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Convert ObjectId to string
    job["_id"] = str(job["_id"])
    if job.get("song_id"):
        job["song_id"] = str(job["song_id"])
    
    return job

@router.get("/jobs/{job_id}/stream")
async def stream_job_status(job_id: str):
    """
    Server-Sent Events stream for real-time job updates.
    Client connects once and receives status updates.
    """
    async def event_generator():
        while True:
            job = await jobs_collection.find_one({"job_id": job_id})
            
            if not job:
                yield f"data: {json.dumps({'error': 'Job not found'})}\n\n"
                break
            
            status = job["status"]
            progress = job.get("progress_percent", 0)
            
            # Send status update
            data = {
                "status": status,
                "progress": progress,
            }
            
            if status == "done" and job.get("song_id"):
                # Fetch song data
                song = await songs_collection.find_one({"_id": job["song_id"]})
                if song:
                    data["song_id"] = str(song["_id"])
                    data["audio_url"] = song.get("file_path_mp3", "")
            
            if status == "failed":
                data["error_message"] = job.get("error_message", "Unknown error")
            
            yield f"data: {json.dumps(data)}\n\n"
            
            # Close connection if job is complete
            if status in ["done", "failed"]:
                break
            
            # Wait before next poll
            import asyncio
            await asyncio.sleep(1)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
