from contextlib import asynccontextmanager
from app.core.database import SessionLocal
import os

@asynccontextmanager
async def lifespan(app):
    """Application lifespan context manager"""
    # Startup
    print("Starting EECS Certificate Platform API...")
    
    # Initialize Redis only if enabled
    redis_enabled = os.getenv("REDIS_ENABLED", "false").lower() == "true"
    if redis_enabled:
        from app.core.redis_client import RedisClient
        redis = await RedisClient.get_instance()
        await redis.ping()
        print("Redis connected")
    else:
        print("Redis caching disabled")
    
    yield
    
    # Shutdown
    print("Shutting down EECS Certificate Platform API...")
    if redis_enabled:
        from app.core.redis_client import RedisClient
        await RedisClient.close()
    print("Application stopped")
