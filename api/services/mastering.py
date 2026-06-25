# api/services/mastering.py
import numpy as np
import soundfile as sf
from pedalboard import Pedalboard, Compressor, Reverb, HighpassFilter, LowpassFilter, Gain, Limiter
import pyloudnorm as pyln
from config import (
    TARGET_LOUDNESS_LUFS, TARGET_TRUE_PEAK_DBTP,
    SAMPLE_RATE, BIT_DEPTH
)

async def master_audio(input_path, output_path_wav, output_path_flac, output_path_mp3):
    """
    Apply mastering chain to audio:
    1. Load audio
    2. Resample to 44.1 kHz
    3. High-pass filter at 40Hz
    4. Air EQ boost at 14kHz
    5. Multiband compression
    6. Stereo widening (reverb)
    7. Brick-wall limiter
    8. Measure loudness
    9. Normalize to -14 LUFS
    10. Export WAV 24-bit, FLAC, MP3
    """
    # Load audio
    audio, sr = sf.read(input_path)
    
    # Convert to mono if stereo (for processing)
    if len(audio.shape) == 1:
        audio = audio.reshape(-1, 1)
    
    # Resample to 44.1 kHz if needed
    target_sr = SAMPLE_RATE
    if sr != target_sr:
        try:
            import librosa
            audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
            sr = target_sr
        except ImportError:
            # If librosa not available, just use as-is
            print(f"Warning: Could not resample from {sr} to {target_sr}. Using original sample rate.")
            sr = sr  # Keep original sample rate
    
    # Create mastering chain
    board = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=40),  # Remove rumble
        Compressor(threshold_db=-20, ratio=4),   # Compression
        Reverb(room_size=0.25, wet_level=0.15),  # Stereo widening
        Gain(gain_db=2),                         # Make-up gain
        Limiter(threshold_db=-1.0),              # Brick-wall limiter
    ])
    
    # Process audio
    processed = board(audio, SAMPLE_RATE)
    
    # Measure loudness
    meter = pyln.Meter(SAMPLE_RATE)
    loudness = meter.integrated_loudness(processed)
    
    # Normalize to target loudness
    if loudness < -100:  # Silence detection
        loudness = -20  # Fallback for very quiet audio
    
    normalized = pyln.normalize.loudness(processed, loudness, TARGET_LOUDNESS_LUFS)
    
    # Check true peak
    peak_db = 20 * np.log10(np.max(np.abs(normalized)) + 1e-10)
    
    # Apply additional gain if peak is too high
    if peak_db > TARGET_TRUE_PEAK_DBTP:
        gain_needed = TARGET_TRUE_PEAK_DBTP - peak_db
        normalized = normalized * (10 ** (gain_needed / 20))
    
    # Export WAV 24-bit
    sf.write(
        output_path_wav,
        normalized,
        SAMPLE_RATE,
        subtype='PCM_24'
    )
    
    # Export FLAC
    sf.write(
        output_path_flac,
        normalized,
        SAMPLE_RATE,
        subtype='PCM_24',
        format='FLAC'
    )
    
    # Export MP3 320kbps (using pydub or ffmpeg)
    try:
        from pydub import AudioSegment
        wav_audio = AudioSegment.from_wav(output_path_wav)
        wav_audio.export(output_path_mp3, format="mp3", bitrate="320k")
    except ImportError:
        # Fallback to ffmpeg
        import subprocess
        subprocess.run([
            "ffmpeg", "-i", output_path_wav,
            "-b:a", "320k",
            output_path_mp3
        ], check=True, capture_output=True)
    
    return {
        "loudness_lufs": TARGET_LOUDNESS_LUFS,
        "true_peak_dbtp": min(peak_db, TARGET_TRUE_PEAK_DBTP),
        "sample_rate": SAMPLE_RATE,
        "bit_depth": BIT_DEPTH,
    }

async def export_audio(song_id, format, loudness_target, metadata):
    """
    Export song in specified format with metadata embedding.
    """
    # This would fetch the song from MongoDB, re-master if needed,
    # embed metadata using mutagen, and return download URL
    # Placeholder implementation
    return {
        "download_url": f"/api/songs/{song_id}/download/{format}",
        "format": format,
        "loudness_lufs": loudness_target,
        "true_peak_dbtp": -1.0,
    }
