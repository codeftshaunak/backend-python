from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.logging import logger

class Database:
    client: AsyncIOMotorClient = None
    database = None

db = Database()

async def get_database():
    return db.database

async def connect_to_mongo():
    try:
        db.client = AsyncIOMotorClient(settings.mongodb_url)
        db.database = db.client[settings.DATABASE_NAME]

        # Test connection
        await db.client.admin.command('ping')
        logger.info("Database connected successfully")
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        raise e

async def close_mongo_connection():
    if db.client:
        db.client.close()
        logger.info("Database connection closed")