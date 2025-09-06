"""
Configuration management for the PTT System backend.
"""
import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Zello API Configuration
    zello_api_url: str = "https://pttregion12.zellowork.com/api"
    zello_network: str = "https://pttregion12.zellowork.com"
    zello_api_key: str = "R5XX52I0G0EYECG4ZV5NOZNOIM17ORTZ"
    zello_username: str = "admin"
    zello_password: str = "123qwe"
    
    # Backend Configuration
    secret_key: str = "your-secret-key-change-in-production"
    debug: bool = True
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Database Configuration
    redis_url: str = "redis://localhost:6379"
    
    # Audio Configuration
    max_audio_duration: int = 30  # seconds
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    
    # JWT Configuration
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24  # 24 hours
    
    # WebSocket Configuration
    websocket_ping_interval: int = 20
    websocket_ping_timeout: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the application settings."""
    return settings
