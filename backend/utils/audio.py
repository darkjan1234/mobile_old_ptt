"""
Audio processing utilities.
"""
import io
import base64
import logging
from typing import Optional, Tuple
import numpy as np
import soundfile as sf
import librosa

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def base64_to_audio(base64_data: str) -> Optional[Tuple[np.ndarray, int]]:
    """Convert base64 encoded audio to numpy array."""
    try:
        # Decode base64
        audio_bytes = base64.b64decode(base64_data)
        
        # Load audio from bytes
        audio_buffer = io.BytesIO(audio_bytes)
        audio_data, sample_rate = sf.read(audio_buffer)
        
        return audio_data, sample_rate
        
    except Exception as e:
        logger.error(f"Error converting base64 to audio: {e}")
        return None


def audio_to_base64(audio_data: np.ndarray, sample_rate: int, format: str = "wav") -> Optional[str]:
    """Convert numpy audio array to base64 encoded string."""
    try:
        # Create buffer
        audio_buffer = io.BytesIO()
        
        # Write audio to buffer
        sf.write(audio_buffer, audio_data, sample_rate, format=format.upper())
        
        # Get bytes and encode to base64
        audio_bytes = audio_buffer.getvalue()
        base64_data = base64.b64encode(audio_bytes).decode('utf-8')
        
        return base64_data
        
    except Exception as e:
        logger.error(f"Error converting audio to base64: {e}")
        return None


def resample_audio(audio_data: np.ndarray, original_sr: int, target_sr: int) -> np.ndarray:
    """Resample audio to target sample rate."""
    try:
        if original_sr == target_sr:
            return audio_data
        
        resampled = librosa.resample(
            audio_data,
            orig_sr=original_sr,
            target_sr=target_sr
        )
        
        return resampled
        
    except Exception as e:
        logger.error(f"Error resampling audio: {e}")
        return audio_data


def normalize_audio(audio_data: np.ndarray) -> np.ndarray:
    """Normalize audio to prevent clipping."""
    try:
        # Convert to float if needed
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # Normalize to [-1, 1] range
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            audio_data = audio_data / max_val
        
        return audio_data
        
    except Exception as e:
        logger.error(f"Error normalizing audio: {e}")
        return audio_data


def convert_to_mono(audio_data: np.ndarray) -> np.ndarray:
    """Convert stereo audio to mono."""
    try:
        if len(audio_data.shape) == 1:
            # Already mono
            return audio_data
        elif len(audio_data.shape) == 2:
            # Convert stereo to mono by averaging channels
            return np.mean(audio_data, axis=1)
        else:
            logger.error(f"Unsupported audio shape: {audio_data.shape}")
            return audio_data
            
    except Exception as e:
        logger.error(f"Error converting to mono: {e}")
        return audio_data


def validate_audio_duration(audio_data: np.ndarray, sample_rate: int) -> bool:
    """Validate that audio duration is within limits."""
    try:
        duration = len(audio_data) / sample_rate
        return duration <= settings.max_audio_duration
        
    except Exception as e:
        logger.error(f"Error validating audio duration: {e}")
        return False


def process_audio_for_transmission(base64_data: str) -> Optional[Tuple[bytes, float]]:
    """Process audio for transmission to Zello API."""
    try:
        # Convert base64 to audio
        audio_result = base64_to_audio(base64_data)
        if not audio_result:
            return None
        
        audio_data, sample_rate = audio_result
        
        # Convert to mono if needed
        audio_data = convert_to_mono(audio_data)
        
        # Validate duration
        if not validate_audio_duration(audio_data, sample_rate):
            logger.error("Audio duration exceeds maximum allowed")
            return None
        
        # Resample to target sample rate
        audio_data = resample_audio(
            audio_data,
            sample_rate,
            settings.audio_sample_rate
        )
        
        # Normalize audio
        audio_data = normalize_audio(audio_data)
        
        # Convert back to bytes (WAV format)
        audio_buffer = io.BytesIO()
        sf.write(
            audio_buffer,
            audio_data,
            settings.audio_sample_rate,
            format='WAV'
        )
        
        audio_bytes = audio_buffer.getvalue()
        duration = len(audio_data) / settings.audio_sample_rate
        
        return audio_bytes, duration
        
    except Exception as e:
        logger.error(f"Error processing audio for transmission: {e}")
        return None


def chunk_audio_data(audio_data: np.ndarray, chunk_size: int = 1024) -> list:
    """Split audio data into chunks for streaming."""
    try:
        chunks = []
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i + chunk_size]
            chunks.append(chunk)
        
        return chunks
        
    except Exception as e:
        logger.error(f"Error chunking audio data: {e}")
        return []


def get_audio_info(base64_data: str) -> Optional[dict]:
    """Get information about audio data."""
    try:
        audio_result = base64_to_audio(base64_data)
        if not audio_result:
            return None
        
        audio_data, sample_rate = audio_result
        
        duration = len(audio_data) / sample_rate
        channels = 1 if len(audio_data.shape) == 1 else audio_data.shape[1]
        
        return {
            "duration": duration,
            "sample_rate": sample_rate,
            "channels": channels,
            "samples": len(audio_data),
            "format": "float32"
        }
        
    except Exception as e:
        logger.error(f"Error getting audio info: {e}")
        return None
