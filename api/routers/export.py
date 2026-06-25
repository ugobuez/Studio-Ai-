# api/routers/export.py
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from services.mastering import export_audio

router = APIRouter()

class ExportRequest(BaseModel):
    song_id: str
    format: str = "wav"  # wav, flac, mp3, stems
    loudness_target: float = -14.0  # LUFS
    metadata: Optional[dict] = None

class ExportResponse(BaseModel):
    download_url: str
    format: str
    loudness_lufs: float
    true_peak_dbtp: float

@router.post("/export", response_model=ExportResponse)
async def export_song(request: ExportRequest):
    """
    Export a song in specified format with mastering.
    Supports: WAV 24-bit, FLAC, MP3 320kbps, Stems ZIP
    """
    try:
        result = await export_audio(
            song_id=request.song_id,
            format=request.format,
            loudness_target=request.loudness_target,
            metadata=request.metadata or {},
        )
        return ExportResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
