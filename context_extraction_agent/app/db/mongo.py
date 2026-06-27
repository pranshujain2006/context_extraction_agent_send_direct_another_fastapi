from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings

_mongo_client: Optional[AsyncIOMotorClient] = None


async def connect_mongo() -> None:
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = AsyncIOMotorClient(settings.mongo_uri)


async def close_mongo() -> None:
    global _mongo_client
    if _mongo_client is not None:
        _mongo_client.close()
        _mongo_client = None


def get_database(database_name: Optional[str] = None) -> AsyncIOMotorDatabase:
    if _mongo_client is None:
        raise RuntimeError("MongoDB client is not connected.")

    db_name = database_name or settings.mongo_db_name
    return _mongo_client[db_name]
