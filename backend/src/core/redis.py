"""Redis connection and caching utilities."""
import json
from typing import Optional, Any

import redis.asyncio as redis

from src.config.settings import get_settings

_settings = get_settings()

class RedisClient:
    """Redis client wrapper."""

    _instance: Optional[redis.Redis] = None

    @classmethod
    async def get_client(cls) -> redis.Redis:
        """Get or create Redis client."""
        if cls._instance is None:
            cls._instance = redis.from_url(
                _settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
        return cls._instance

    @classmethod
    async def close(cls):
        """Close Redis connection."""
        if cls._instance:
            await cls._instance.close()
            cls._instance = None

    @classmethod
    async def get(cls, key: str) -> Optional[Any]:
        """Get value from cache."""
        client = await cls.get_client()
        value = await client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    @classmethod
    async def set(cls, key: str, value: Any, expire: int = 3600):
        """Set value in cache with expiration."""
        client = await cls.get_client()
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await client.set(key, value, ex=expire)

    @classmethod
    async def delete(cls, key: str):
        """Delete value from cache."""
        client = await cls.get_client()
        await client.delete(key)

    @classmethod
    async def publish(cls, channel: str, message: Any):
        """Publish message to channel."""
        client = await cls.get_client()
        if isinstance(message, (dict, list)):
            message = json.dumps(message)
        await client.publish(channel, message)


async def get_redis() -> RedisClient:
    """Get Redis client dependency."""
    return RedisClient
