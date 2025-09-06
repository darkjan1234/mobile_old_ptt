"""
Audio transmission API routes.
"""
import logging
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, Request, UploadFile, File
from fastapi.responses import JSONResponse

from models.schemas import (
    AudioTransmissionRequest,
    AudioTransmissionResponse,
    AudioTransmission,
    RecentTransmissionsResponse
)
from services.zello_service import ZelloService
from services.redis_service import RedisService
from utils.auth import get_current_user
from utils.audio import process_audio_for_transmission, get_audio_info

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/transmit", response_model=AudioTransmissionResponse)
async def transmit_audio(
    transmission_request: AudioTransmissionRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Transmit audio to a Zello channel."""
    try:
        # Get services
        zello_service: ZelloService = request.app.state.zello
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        username = current_user.get("username")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Process audio data
        audio_result = process_audio_for_transmission(transmission_request.audio_data)
        if not audio_result:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid audio data"
            )
        
        audio_bytes, duration = audio_result
        
        # Send audio to Zello
        transmission_id = await zello_service.send_audio(
            zello_token,
            transmission_request.channel_id,
            audio_bytes
        )
        
        if not transmission_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to transmit audio"
            )
        
        # Store transmission record
        transmission_record = {
            "id": transmission_id,
            "channel_id": transmission_request.channel_id,
            "user_id": user_id,
            "username": username,
            "duration": duration,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "completed"
        }
        
        # Store in Redis for recent transmissions
        await redis_service.set(
            f"transmission:{transmission_id}",
            transmission_record,
            expire=3600  # 1 hour
        )
        
        logger.info(f"Audio transmitted successfully: {transmission_id}")
        
        return AudioTransmissionResponse(
            transmission_id=transmission_id,
            status="completed",
            message="Audio transmitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error transmitting audio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error transmitting audio"
        )


@router.post("/upload", response_model=AudioTransmissionResponse)
async def upload_audio_file(
    channel_id: str,
    audio_file: UploadFile = File(...),
    request: Request = None,
    current_user: dict = Depends(get_current_user)
):
    """Upload and transmit audio file."""
    try:
        # Validate file type
        if not audio_file.content_type.startswith('audio/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an audio file"
            )
        
        # Read file content
        audio_content = await audio_file.read()
        
        # Get services
        zello_service: ZelloService = request.app.state.zello
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        username = current_user.get("username")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Send audio to Zello
        transmission_id = await zello_service.send_audio(
            zello_token,
            channel_id,
            audio_content
        )
        
        if not transmission_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to transmit audio file"
            )
        
        logger.info(f"Audio file transmitted successfully: {transmission_id}")
        
        return AudioTransmissionResponse(
            transmission_id=transmission_id,
            status="completed",
            message="Audio file transmitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading audio file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error uploading audio file"
        )


@router.get("/info")
async def get_audio_info_endpoint(
    audio_data: str,
    current_user: dict = Depends(get_current_user)
):
    """Get information about audio data."""
    try:
        audio_info = get_audio_info(audio_data)
        if not audio_info:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid audio data"
            )
        
        return audio_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting audio info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing audio data"
        )


@router.get("/recent/{channel_id}", response_model=RecentTransmissionsResponse)
async def get_recent_transmissions(
    channel_id: str,
    limit: int = 20,
    request: Request = None,
    current_user: dict = Depends(get_current_user)
):
    """Get recent audio transmissions for a channel."""
    try:
        redis_service: RedisService = request.app.state.redis
        
        # This is a simplified implementation
        # In a real application, you might want to use a proper database
        # or implement a more sophisticated caching strategy
        
        transmissions = []
        
        # For now, return empty list
        # In production, you would query your database or cache
        
        return RecentTransmissionsResponse(
            transmissions=transmissions,
            total=len(transmissions)
        )
        
    except Exception as e:
        logger.error(f"Error getting recent transmissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving recent transmissions"
        )


@router.get("/transmission/{transmission_id}")
async def get_transmission_details(
    transmission_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get details of a specific transmission."""
    try:
        redis_service: RedisService = request.app.state.redis
        
        # Get transmission record
        transmission = await redis_service.get(f"transmission:{transmission_id}")
        
        if not transmission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transmission not found"
            )
        
        return transmission
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting transmission details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving transmission details"
        )
