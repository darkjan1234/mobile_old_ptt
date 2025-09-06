"""
Channels API routes.
"""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, Request

from models.schemas import (
    ChannelInfo,
    ChannelListResponse,
    ChannelUser,
    ChannelUsersResponse
)
from services.zello_service import ZelloService
from services.redis_service import RedisService
from utils.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=ChannelListResponse)
async def get_channels(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get list of available channels."""
    try:
        # Get services
        zello_service: ZelloService = request.app.state.zello
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Get channels from Zello API
        channels = await zello_service.get_channels(zello_token)
        
        logger.info(f"Retrieved {len(channels)} channels for user {current_user.get('username')}")
        
        return ChannelListResponse(
            channels=channels,
            total=len(channels)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting channels: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving channels"
        )


@router.get("/{channel_id}", response_model=ChannelInfo)
async def get_channel_details(
    channel_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get details of a specific channel."""
    try:
        # Get services
        zello_service: ZelloService = request.app.state.zello
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Get all channels and find the specific one
        channels = await zello_service.get_channels(zello_token)
        
        channel = next((c for c in channels if c.id == channel_id), None)
        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Channel not found"
            )
        
        return channel
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting channel details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving channel details"
        )


@router.get("/{channel_id}/users", response_model=ChannelUsersResponse)
async def get_channel_users(
    channel_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get users in a specific channel."""
    try:
        # Get services
        zello_service: ZelloService = request.app.state.zello
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Get channel users from Zello API
        users_data = await zello_service.get_channel_users(zello_token, channel_id)
        
        # Convert to ChannelUser objects
        users = []
        for user_data in users_data:
            user = ChannelUser(
                id=user_data.get("id"),
                username=user_data.get("username"),
                display_name=user_data.get("display_name", user_data.get("username")),
                status=user_data.get("status", "online"),
                last_seen=user_data.get("last_seen")
            )
            users.append(user)
        
        logger.info(f"Retrieved {len(users)} users for channel {channel_id}")
        
        return ChannelUsersResponse(
            users=users,
            total=len(users)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting channel users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving channel users"
        )


@router.post("/{channel_id}/join")
async def join_channel(
    channel_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Join a channel."""
    try:
        # Get services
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
        
        # Store user's current channel
        await redis_service.set(
            f"user_channel:{user_id}",
            channel_id,
            expire=3600  # 1 hour
        )
        
        logger.info(f"User {username} joined channel {channel_id}")
        
        return {"message": f"Successfully joined channel {channel_id}"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error joining channel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error joining channel"
        )


@router.post("/{channel_id}/leave")
async def leave_channel(
    channel_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Leave a channel."""
    try:
        # Get services
        redis_service: RedisService = request.app.state.redis
        
        user_id = current_user.get("sub")
        username = current_user.get("username")
        
        # Remove user's current channel
        await redis_service.delete(f"user_channel:{user_id}")
        
        logger.info(f"User {username} left channel {channel_id}")
        
        return {"message": f"Successfully left channel {channel_id}"}
        
    except Exception as e:
        logger.error(f"Error leaving channel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error leaving channel"
        )


@router.get("/{channel_id}/status")
async def get_channel_status(
    channel_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get current status of a channel."""
    try:
        # Get services
        redis_service: RedisService = request.app.state.redis
        
        # This is a simplified implementation
        # In a real application, you would get real-time status from Zello
        
        return {
            "channel_id": channel_id,
            "active_users": 0,
            "current_speaker": None,
            "last_activity": None
        }
        
    except Exception as e:
        logger.error(f"Error getting channel status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving channel status"
        )
