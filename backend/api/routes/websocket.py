"""
WebSocket routes for real-time communication.
"""
import json
import logging
import asyncio
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.websockets import WebSocketState

from services.redis_service import RedisService
from services.zello_service import ZelloService
from utils.auth import verify_token
from models.schemas import WebSocketMessage, AudioStreamMessage, ChannelStatusMessage, UserStatusMessage

logger = logging.getLogger(__name__)

router = APIRouter()

# Store active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_channels: Dict[str, str] = {}  # user_id -> channel_id
        self.channel_users: Dict[str, Set[str]] = {}  # channel_id -> set of user_ids
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept WebSocket connection and store it."""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        logger.info(f"WebSocket connected for user: {user_id}")
    
    def disconnect(self, user_id: str):
        """Remove WebSocket connection."""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        # Remove from channel
        if user_id in self.user_channels:
            channel_id = self.user_channels[user_id]
            if channel_id in self.channel_users:
                self.channel_users[channel_id].discard(user_id)
                if not self.channel_users[channel_id]:
                    del self.channel_users[channel_id]
            del self.user_channels[user_id]
        
        logger.info(f"WebSocket disconnected for user: {user_id}")
    
    async def send_personal_message(self, message: dict, user_id: str):
        """Send message to specific user."""
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            if websocket.client_state == WebSocketState.CONNECTED:
                try:
                    await websocket.send_text(json.dumps(message))
                except Exception as e:
                    logger.error(f"Error sending message to user {user_id}: {e}")
    
    async def broadcast_to_channel(self, message: dict, channel_id: str, exclude_user: str = None):
        """Broadcast message to all users in a channel."""
        if channel_id in self.channel_users:
            for user_id in self.channel_users[channel_id]:
                if exclude_user and user_id == exclude_user:
                    continue
                await self.send_personal_message(message, user_id)
    
    def join_channel(self, user_id: str, channel_id: str):
        """Add user to channel."""
        # Remove from previous channel
        if user_id in self.user_channels:
            old_channel = self.user_channels[user_id]
            if old_channel in self.channel_users:
                self.channel_users[old_channel].discard(user_id)
        
        # Add to new channel
        self.user_channels[user_id] = channel_id
        if channel_id not in self.channel_users:
            self.channel_users[channel_id] = set()
        self.channel_users[channel_id].add(user_id)
        
        logger.info(f"User {user_id} joined channel {channel_id}")
    
    def leave_channel(self, user_id: str):
        """Remove user from current channel."""
        if user_id in self.user_channels:
            channel_id = self.user_channels[user_id]
            if channel_id in self.channel_users:
                self.channel_users[channel_id].discard(user_id)
            del self.user_channels[user_id]
            logger.info(f"User {user_id} left channel {channel_id}")

manager = ConnectionManager()


async def get_current_user_ws(token: str) -> dict:
    """Get current user from WebSocket token."""
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token required"
        )
    
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    return payload


@router.websocket("/connect")
async def websocket_endpoint(websocket: WebSocket, token: str = None):
    """Main WebSocket endpoint for real-time communication."""
    user_id = None
    
    try:
        # Authenticate user
        if not token:
            await websocket.close(code=4001, reason="Token required")
            return
        
        user_data = await get_current_user_ws(token)
        user_id = user_data.get("sub")
        username = user_data.get("username")
        
        # Connect WebSocket
        await manager.connect(websocket, user_id)
        
        # Send connection confirmation
        await manager.send_personal_message({
            "type": "connection_established",
            "user_id": user_id,
            "username": username,
            "timestamp": WebSocketMessage().timestamp.isoformat()
        }, user_id)
        
        # Listen for messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                await handle_websocket_message(websocket, user_id, username, message)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, user_id)
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}")
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Error processing message"
                }, user_id)
    
    except HTTPException as e:
        await websocket.close(code=4001, reason=e.detail)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=4000, reason="Internal error")
    
    finally:
        if user_id:
            manager.disconnect(user_id)


async def handle_websocket_message(websocket: WebSocket, user_id: str, username: str, message: dict):
    """Handle incoming WebSocket messages."""
    message_type = message.get("type")
    
    if message_type == "join_channel":
        await handle_join_channel(user_id, username, message)
    
    elif message_type == "leave_channel":
        await handle_leave_channel(user_id, username, message)
    
    elif message_type == "audio_stream":
        await handle_audio_stream(user_id, username, message)
    
    elif message_type == "ping":
        await manager.send_personal_message({
            "type": "pong",
            "timestamp": WebSocketMessage().timestamp.isoformat()
        }, user_id)
    
    else:
        await manager.send_personal_message({
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        }, user_id)


async def handle_join_channel(user_id: str, username: str, message: dict):
    """Handle user joining a channel."""
    channel_id = message.get("channel_id")
    if not channel_id:
        await manager.send_personal_message({
            "type": "error",
            "message": "channel_id required"
        }, user_id)
        return
    
    # Join channel
    manager.join_channel(user_id, channel_id)
    
    # Notify user
    await manager.send_personal_message({
        "type": "channel_joined",
        "channel_id": channel_id,
        "timestamp": WebSocketMessage().timestamp.isoformat()
    }, user_id)
    
    # Notify other users in channel
    await manager.broadcast_to_channel({
        "type": "user_joined",
        "user_id": user_id,
        "username": username,
        "channel_id": channel_id,
        "timestamp": WebSocketMessage().timestamp.isoformat()
    }, channel_id, exclude_user=user_id)


async def handle_leave_channel(user_id: str, username: str, message: dict):
    """Handle user leaving a channel."""
    if user_id not in manager.user_channels:
        return
    
    channel_id = manager.user_channels[user_id]
    
    # Leave channel
    manager.leave_channel(user_id)
    
    # Notify user
    await manager.send_personal_message({
        "type": "channel_left",
        "channel_id": channel_id,
        "timestamp": WebSocketMessage().timestamp.isoformat()
    }, user_id)
    
    # Notify other users in channel
    await manager.broadcast_to_channel({
        "type": "user_left",
        "user_id": user_id,
        "username": username,
        "channel_id": channel_id,
        "timestamp": WebSocketMessage().timestamp.isoformat()
    }, channel_id)


async def handle_audio_stream(user_id: str, username: str, message: dict):
    """Handle audio streaming message."""
    if user_id not in manager.user_channels:
        await manager.send_personal_message({
            "type": "error",
            "message": "Not in any channel"
        }, user_id)
        return
    
    channel_id = manager.user_channels[user_id]
    
    # Create audio stream message
    audio_message = {
        "type": "audio_stream",
        "channel_id": channel_id,
        "user_id": user_id,
        "username": username,
        "audio_data": message.get("audio_data"),
        "chunk_index": message.get("chunk_index", 0),
        "total_chunks": message.get("total_chunks", 1),
        "transmission_id": message.get("transmission_id"),
        "timestamp": WebSocketMessage().timestamp.isoformat()
    }
    
    # Broadcast to channel (excluding sender)
    await manager.broadcast_to_channel(audio_message, channel_id, exclude_user=user_id)
