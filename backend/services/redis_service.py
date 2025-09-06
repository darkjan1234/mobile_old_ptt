"""
Redis service for caching and session management.
"""
import json
import logging
from typing import Optional, Any, Dict
import redis.asyncio as redis
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class RedisService:
    """Redis service for caching and session management."""
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis_client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self.redis_client.ping()
            logger.info("Connected to Redis successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Disconnected from Redis")
    
    async def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """Set a value in Redis."""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            result = await self.redis_client.set(key, value, ex=expire)
            return result
        except Exception as e:
            logger.error(f"Error setting Redis key {key}: {e}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get a value from Redis."""
        try:
            value = await self.redis_client.get(key)
            if value is None:
                return None
            
            # Try to parse as JSON
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            logger.error(f"Error getting Redis key {key}: {e}")
            return None
    
    async def delete(self, key: str) -> bool:
        """Delete a key from Redis."""
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error deleting Redis key {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists in Redis."""
        try:
            result = await self.redis_client.exists(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error checking Redis key {key}: {e}")
            return False
    
    async def set_user_session(self, user_id: str, session_data: Dict[str, Any]) -> bool:
        """Set user session data."""
        key = f"session:{user_id}"
        return await self.set(key, session_data, expire=settings.jwt_expire_minutes * 60)
    
    async def get_user_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user session data."""
        key = f"session:{user_id}"
        return await self.get(key)
    
    async def delete_user_session(self, user_id: str) -> bool:
        """Delete user session."""
        key = f"session:{user_id}"
        return await self.delete(key)
    
    async def set_zello_token(self, user_id: str, token: str) -> bool:
        """Set Zello API token for user."""
        key = f"zello_token:{user_id}"
        return await self.set(key, token, expire=settings.jwt_expire_minutes * 60)
    
    async def get_zello_token(self, user_id: str) -> Optional[str]:
        """Get Zello API token for user."""
        key = f"zello_token:{user_id}"
        return await self.get(key)
    
    async def delete_zello_token(self, user_id: str) -> bool:
        """Delete Zello API token for user."""
        key = f"zello_token:{user_id}"
        return await self.delete(key)
