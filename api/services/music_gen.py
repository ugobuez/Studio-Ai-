# api/services/music_gen.py
import logging
from config import MUSIC_MODELS, MODEL_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def run_model(model_name, request):
    """
    Run a specific music generation model.
    Returns: {"success": bool, "audio_path": str, "model_used": str}
    """
    logger.info(f"Attempting to generate music with model: {model_name}")
    
    if model_name == "heartmula":
        return await run_heartmula(request)
    elif model_name == "yue":
        return await run_yue(request)
    elif model_name == "ace-step":
        return await run_ace_step(request)
    elif model_name == "musicgen-large":
        return await run_musicgen(request)
    else:
        raise ValueError(f"Unknown model: {model_name}")

async def run_heartmula(request):
    """
    Run HeartMuLa model for music generation.
    """
    try:
        # Placeholder implementation
        # In production, this would:
        # 1. Load HeartMuLa model
        # 2. Process lyrics and style tags
        # 3. Generate audio tokens
        # 4. Decode with HeartCodec
        # 5. Save to temporary file
        
        logger.info("HeartMuLa generation simulated")
        return {
            "success": True,
            "audio_path": "/tmp/generated_heartmula.wav",
            "model_used": "heartmula",
        }
    except Exception as e:
        logger.error(f"HeartMuLa failed: {e}")
        raise

async def run_yue(request):
    """
    Run YuE model for music generation.
    """
    try:
        # Placeholder implementation
        logger.info("YuE generation simulated")
        return {
            "success": True,
            "audio_path": "/tmp/generated_yue.wav",
            "model_used": "yue",
        }
    except Exception as e:
        logger.error(f"YuE failed: {e}")
        raise

async def run_ace_step(request):
    """
    Run ACE-Step 1.5 model for music generation.
    """
    try:
        # Placeholder implementation
        logger.info("ACE-Step generation simulated")
        return {
            "success": True,
            "audio_path": "/tmp/generated_ace_step.wav",
            "model_used": "ace-step",
        }
    except Exception as e:
        logger.error(f"ACE-Step failed: {e}")
        raise

async def run_musicgen(request):
    """
    Run MusicGen Large for instrumental generation.
    """
    try:
        # Placeholder implementation
        # Note: MusicGen doesn't generate vocals
        # Would need to pair with Bark or other TTS for vocals
        logger.info("MusicGen generation simulated")
        return {
            "success": True,
            "audio_path": "/tmp/generated_musicgen.wav",
            "model_used": "musicgen-large",
        }
    except Exception as e:
        logger.error(f"MusicGen failed: {e}")
        raise

async def generate_music(request):
    """
    Generate music with automatic fallback chain.
    Tries each model in MUSIC_MODELS until one succeeds.
    """
    last_error = None
    
    for model_name in MUSIC_MODELS:
        try:
            logger.info(f"Trying model: {model_name}")
            result = await run_model(model_name, request)
            if result["success"]:
                logger.info(f"Successfully generated with {model_name}")
                return result
        except Exception as e:
            logger.warning(f"Model {model_name} failed: {e}. Trying next.")
            last_error = e
    
    # All models failed
    raise Exception(f"All music models failed. Last error: {last_error}")
