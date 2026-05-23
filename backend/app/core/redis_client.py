import redis.asyncio as redis
from app.core.config import settings

class RedisClient:
    _instance = None
    _redis = None
    
    @classmethod
    async def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        if cls._redis is None:
            cls._redis = await redis.from_url(
                settings.REDIS_URL,
                encoding="utf8",
                decode_responses=True
            )
        return cls._redis
    
    @classmethod
    async def close(cls):
        if cls._redis:
            await cls._redis.close()
            cls._redis = None

async def get_redis():
    return await RedisClient.get_instance()
