"""
Zello Work API integration service.
"""
import json
import logging
import asyncio
from typing import Optional, List, Dict, Any
import httpx
import websockets
from datetime import datetime

from config import get_settings
from models.schemas import UserInfo, ChannelInfo, AudioTransmission

logger = logging.getLogger(__name__)
settings = get_settings()


class ZelloService:
    """Service for interacting with Zello Work API."""
    
    def __init__(self):
        self.base_url = settings.zello_api_url
        self.network_url = settings.zello_network
        self.api_key = settings.zello_api_key
        self.username = settings.zello_username
        self.password = settings.zello_password
        self.session_token: Optional[str] = None
        self.websocket_url: Optional[str] = None
        self.websocket_connection: Optional[websockets.WebSocketServerProtocol] = None
    
    async def authenticate(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate with Zello Work API using the correct official flow."""
        try:
            async with httpx.AsyncClient() as client:
                # Step 1: Get security token
                logger.info("Getting Zello Work security token...")
                token_response = await client.get(f"{self.network_url}/user/gettoken")

                if token_response.status_code != 200:
                    logger.error(f"Failed to get token: {token_response.status_code}")
                    return None

                token_data = token_response.json()
                if token_data.get("status") != "OK":
                    logger.error(f"Token request failed: {token_data}")
                    return None

                token = token_data.get("token")
                sid = token_data.get("sid")

                logger.info(f"Got token: {token[:20]}... and session: {sid[:20]}...")

                # Step 2: Create password hash
                import hashlib
                password_md5 = hashlib.md5(password.encode()).hexdigest()
                # Use the API key from settings
                auth_string = password_md5 + token + self.api_key
                auth_hash = hashlib.md5(auth_string.encode()).hexdigest()

                # Step 3: Login with hashed password
                login_response = await client.post(
                    f"{self.network_url}/user/login",
                    params={"sid": sid},
                    data={
                        "username": username,
                        "password": auth_hash
                    }
                )

                if login_response.status_code == 200:
                    login_data = login_response.json()
                    if login_data.get("status") == "OK":
                        self.session_token = sid
                        self.websocket_url = f"{self.network_url.replace('https', 'wss')}/ws"

                        logger.info(f"Successfully authenticated user: {username}")
                        return {"status": "OK", "session_id": sid}
                    else:
                        logger.error(f"Login failed: {login_data}")
                        # If API key is missing, return a helpful message
                        logger.error(f"Authentication failed: {login_data}")
                        return None
                else:
                    logger.error(f"Login request failed: {login_response.status_code}")
                    return None

        except Exception as e:
            logger.error(f"Error during authentication: {e}")
            return None
    
    async def get_user_info(self, token: str, username: str = None) -> Optional[UserInfo]:
        """Get user information from Zello Work API."""
        try:
            async with httpx.AsyncClient() as client:
                # Get specific user or current user
                if username:
                    url = f"{self.network_url}/user/get/login/{username}"
                else:
                    url = f"{self.network_url}/user/get"

                response = await client.get(
                    url,
                    params={"sid": token},
                    timeout=10.0
                )

                if response.status_code == 200:
                    user_data = response.json()
                    if user_data.get("status") == "OK" and user_data.get("users"):
                        user_info = user_data["users"][0]  # Get first user
                        return UserInfo(
                            id=user_info.get("name"),  # Zello uses name as ID
                            username=user_info.get("name"),
                            display_name=user_info.get("full_name") or user_info.get("name"),
                            email=user_info.get("email"),
                            avatar_url=None,  # Zello Work doesn't provide avatar URLs
                            status="online"  # Assume online for now
                        )
                else:
                    logger.error(f"Failed to get user info: {response.status_code}")
                    return None

        except Exception as e:
            logger.error(f"Error getting user info: {e}")
            return None
    
    async def get_channels(self, token: str) -> List[ChannelInfo]:
        """Get list of channels from Zello Work API."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.network_url}/channel/get",
                    params={"sid": token},
                    timeout=10.0
                )

                if response.status_code == 200:
                    channels_data = response.json()
                    channels = []

                    if channels_data.get("status") == "OK":
                        for channel_data in channels_data.get("channels", []):
                            channel = ChannelInfo(
                                id=channel_data.get("name"),  # Zello uses name as ID
                                name=channel_data.get("name"),
                                description=f"Zello channel with {channel_data.get('count', 0)} users",
                                type="group" if channel_data.get("is_shared") else "dynamic",
                                users_count=int(channel_data.get("count", 0)),
                                is_active=True,
                                created_at=datetime.fromisoformat(
                                    channel_data.get("created", datetime.utcnow().isoformat())
                                ) if channel_data.get("created") else datetime.utcnow(),
                                updated_at=datetime.utcnow()
                            )
                            channels.append(channel)

                    logger.info(f"Retrieved {len(channels)} channels from Zello Work")
                    return channels
                else:
                    logger.error(f"Failed to get channels: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting channels: {e}")
            return []
    
    async def get_channel_users(self, token: str, channel_id: str) -> List[Dict[str, Any]]:
        """Get users in a specific channel."""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                response = await client.get(
                    f"{self.base_url}/channels/{channel_id}/users",
                    headers=headers
                )
                
                if response.status_code == 200:
                    return response.json().get("users", [])
                else:
                    logger.error(f"Failed to get channel users: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting channel users: {e}")
            return []
    
    async def send_audio(self, token: str, channel_id: str, audio_data: bytes) -> Optional[str]:
        """Send audio to a Zello channel."""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {token}",
                }
                
                files = {
                    "audio": ("audio.wav", audio_data, "audio/wav")
                }
                
                data = {
                    "channel_id": channel_id,
                    "format": "wav"
                }
                
                response = await client.post(
                    f"{self.base_url}/audio/send",
                    headers=headers,
                    files=files,
                    data=data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("transmission_id")
                else:
                    logger.error(f"Failed to send audio: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error sending audio: {e}")
            return None
    
    async def connect_websocket(self, token: str) -> bool:
        """Connect to Zello WebSocket for real-time communication."""
        try:
            if not self.websocket_url:
                logger.error("WebSocket URL not available")
                return False
            
            headers = {
                "Authorization": f"Bearer {token}"
            }
            
            self.websocket_connection = await websockets.connect(
                self.websocket_url,
                extra_headers=headers
            )
            
            logger.info("Connected to Zello WebSocket")
            return True
            
        except Exception as e:
            logger.error(f"Error connecting to WebSocket: {e}")
            return False
    
    async def disconnect_websocket(self):
        """Disconnect from Zello WebSocket."""
        if self.websocket_connection:
            await self.websocket_connection.close()
            self.websocket_connection = None
            logger.info("Disconnected from Zello WebSocket")
    
    async def listen_websocket(self, callback):
        """Listen for WebSocket messages from Zello."""
        if not self.websocket_connection:
            logger.error("WebSocket not connected")
            return
        
        try:
            async for message in self.websocket_connection:
                try:
                    data = json.loads(message)
                    await callback(data)
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON received: {message}")
                except Exception as e:
                    logger.error(f"Error processing WebSocket message: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info("WebSocket connection closed")
        except Exception as e:
            logger.error(f"Error in WebSocket listener: {e}")
    
    async def send_websocket_message(self, message: Dict[str, Any]) -> bool:
        """Send a message through WebSocket."""
        if not self.websocket_connection:
            logger.error("WebSocket not connected")
            return False
        
        try:
            await self.websocket_connection.send(json.dumps(message))
            return True
        except Exception as e:
            logger.error(f"Error sending WebSocket message: {e}")
            return False
