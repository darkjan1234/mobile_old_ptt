"""
Pydantic models for request/response schemas.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


# Authentication Models
class LoginRequest(BaseModel):
    """Login request model."""
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)
    remember_me: bool = False


class LoginResponse(BaseModel):
    """Login response model."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: "UserInfo"


class UserInfo(BaseModel):
    """User information model."""
    id: str
    username: str
    display_name: str
    email: Optional[str] = None
    avatar_url: Optional[str] = None
    status: str = "online"


# Channel Models
class ChannelInfo(BaseModel):
    """Channel information model."""
    id: str
    name: str
    description: Optional[str] = None
    type: str = "group"  # group, direct, broadcast
    users_count: int = 0
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class ChannelListResponse(BaseModel):
    """Channel list response model."""
    channels: List[ChannelInfo]
    total: int


class ChannelUser(BaseModel):
    """Channel user model."""
    id: str
    username: str
    display_name: str
    status: str = "online"  # online, offline, busy
    last_seen: Optional[datetime] = None


class ChannelUsersResponse(BaseModel):
    """Channel users response model."""
    users: List[ChannelUser]
    total: int


# Audio Models
class AudioTransmission(BaseModel):
    """Audio transmission model."""
    id: str
    channel_id: str
    user_id: str
    username: str
    display_name: str
    duration: float  # seconds
    timestamp: datetime
    audio_url: Optional[str] = None
    status: str = "completed"  # recording, completed, failed


class AudioTransmissionRequest(BaseModel):
    """Audio transmission request model."""
    channel_id: str
    audio_data: str  # base64 encoded audio
    duration: float
    format: str = "wav"


class AudioTransmissionResponse(BaseModel):
    """Audio transmission response model."""
    transmission_id: str
    status: str
    message: str


class RecentTransmissionsResponse(BaseModel):
    """Recent transmissions response model."""
    transmissions: List[AudioTransmission]
    total: int


# WebSocket Models
class WebSocketMessage(BaseModel):
    """WebSocket message model."""
    type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AudioStreamMessage(BaseModel):
    """Audio stream WebSocket message."""
    type: str = "audio_stream"
    channel_id: str
    user_id: str
    username: str
    audio_data: str  # base64 encoded
    chunk_index: int
    total_chunks: int
    transmission_id: str


class ChannelStatusMessage(BaseModel):
    """Channel status WebSocket message."""
    type: str = "channel_status"
    channel_id: str
    users_online: int
    active_transmission: Optional[str] = None


class UserStatusMessage(BaseModel):
    """User status WebSocket message."""
    type: str = "user_status"
    user_id: str
    username: str
    status: str  # online, offline, busy, speaking
    channel_id: Optional[str] = None


# Error Models
class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Update forward references
LoginResponse.model_rebuild()
