import redis.asyncio as redis
from app.core.config import settings
from app.core.logging import logger

class RedisClient:
    client: redis.Redis = None

redis_client = RedisClient()

async def get_redis():
    return redis_client.client

async def connect_to_redis():
    try:
        redis_client.client = redis.from_url(settings.redis_url)

        # Test connection
        await redis_client.client.ping()
        logger.info("Redis connected successfully")
    except Exception as e:
        logger.error(f"Redis connection error: {e}")
        raise e

async def close_redis_connection():
    if redis_client.client:
        await redis_client.client.close()
        logger.info("Redis connection closed")