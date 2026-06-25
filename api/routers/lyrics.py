# api/routers/lyrics.py
from fastapi import APIRouter
from pydantic import BaseModel
from services.lyrics_gen import generate_lyrics

router = APIRouter()

class LyricsRequest(BaseModel):
    theme: str
    genre: str
    mood: str

class LyricsResponse(BaseModel):
    lyrics: str
    warning: Optional[str] = None

@router.post("/lyrics", response_model=LyricsResponse)
async def generate_lyrics_endpoint(request: LyricsRequest):
    """
    Generate song lyrics using Ollama (llama3 or mistral).
    Returns structured lyrics with [Verse], [Chorus], [Bridge], [Outro] tags.
    """
    result = await generate_lyrics(request.theme, request.genre, request.mood)
    return LyricsResponse(**result)
