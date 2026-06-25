# api/services/lyrics_gen.py
import httpx
import os
import subprocess
from config import OLLAMA_URL, OLLAMA_MODEL

SYSTEM_PROMPT = """
You are a professional songwriter. Given a genre, theme, and mood,
output ONLY structured song lyrics using these section tags:
[Intro], [Verse 1], [Pre-Chorus], [Chorus], [Verse 2], [Bridge], [Outro]
Write 3-4 lines per section. No explanations. Only the lyrics.
"""

async def check_ollama_available():
    """Check if Ollama is running and has models available"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            return response.status_code == 200
    except Exception:
        return False

async def get_available_models():
    """Get list of available Ollama models"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
    except Exception:
        return []
    return []

async def pull_model(model_name):
    """Pull an Ollama model if not available"""
    try:
        subprocess.run(["ollama", "pull", model_name], check=True, capture_output=True)
        return True
    except Exception as e:
        print(f"Failed to pull model {model_name}: {e}")
        return False

async def generate_lyrics(theme, genre, mood):
    """
    Generate song lyrics using Ollama.
    Returns: {"lyrics": str, "warning": Optional[str]}
    """
    # Check if Ollama is available
    if not await check_ollama_available():
        return {
            "lyrics": f"[Verse 1]\n{theme} in the {genre} style\nFeeling {mood} tonight\n\n[Chorus]\nThis is a placeholder song\nGenerated without Ollama\n\n[Outro]\nFade out...",
            "warning": "Ollama offline - using placeholder lyrics"
        }
    
    # Get available models
    available_models = await get_available_models()
    model_to_use = OLLAMA_MODEL
    
    # Try to use preferred model, or pull it
    if model_to_use not in available_models:
        if not available_models:
            # No models available, try to pull llama3
            await pull_model("llama3")
            model_to_use = "llama3"
        else:
            # Use first available model
            model_to_use = available_models[0]
    
    # Construct prompt
    user_prompt = f"Genre: {genre}\nTheme: {theme}\nMood: {mood}\n\nWrite a song with these characteristics."
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": model_to_use,
                    "system": SYSTEM_PROMPT,
                    "prompt": user_prompt,
                    "stream": False,
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                lyrics = data.get("response", "").strip()
                return {"lyrics": lyrics}
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
                
    except Exception as e:
        print(f"Lyrics generation failed: {e}")
        return {
            "lyrics": f"[Verse 1]\n{theme} in the {genre} style\nFeeling {mood} tonight\n\n[Chorus]\nThis is a placeholder song\nGeneration failed\n\n[Outro]\nFade out...",
            "warning": f"Lyrics generation failed: {str(e)}"
        }
