from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from app.core.database import get_database

class BaseModel:
    collection_name: str = None

    @classmethod
    async def get_collection(cls) -> AsyncIOMotorCollection:
        db = await get_database()
        return db[cls.collection_name]

    @classmethod
    async def create(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new document"""
        collection = await cls.get_collection()

        # Add timestamps
        now = datetime.utcnow()
        data.update({
            "created_at": now,
            "updated_at": now,
            "is_deleted": False,
            "status": data.get("status", 1)
        })

        result = await collection.insert_one(data)
        created_doc = await collection.find_one({"_id": result.inserted_id})
        return created_doc

    @classmethod
    async def find_by_id(cls, id: str) -> Optional[Dict[str, Any]]:
        """Find document by ID"""
        collection = await cls.get_collection()
        return await collection.find_one({
            "_id": ObjectId(id),
            "is_deleted": False
        })

    @classmethod
    async def find_one(cls, filter_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find one document by filter"""
        collection = await cls.get_collection()
        filter_dict["is_deleted"] = False
        return await collection.find_one(filter_dict)

    @classmethod
    async def find_many(
        cls,
        filter_dict: Dict[str, Any] = None,
        limit: int = None,
        skip: int = None,
        sort: Dict[str, int] = None
    ) -> list:
        """Find multiple documents"""
        collection = await cls.get_collection()
        filter_dict = filter_dict or {}
        filter_dict["is_deleted"] = False

        cursor = collection.find(filter_dict)

        if sort:
            cursor = cursor.sort(list(sort.items()))
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)

        return await cursor.to_list(length=None)

    @classmethod
    async def update_by_id(cls, id: str, update_data: Dict[str, Any]) -> bool:
        """Update document by ID"""
        collection = await cls.get_collection()
        update_data["updated_at"] = datetime.utcnow()

        result = await collection.update_one(
            {"_id": ObjectId(id), "is_deleted": False},
            {"$set": update_data}
        )
        return result.modified_count > 0

    @classmethod
    async def update_one(cls, filter_dict: Dict[str, Any], update_data: Dict[str, Any]) -> bool:
        """Update one document by filter"""
        collection = await cls.get_collection()
        filter_dict["is_deleted"] = False
        update_data["updated_at"] = datetime.utcnow()

        result = await collection.update_one(filter_dict, {"$set": update_data})
        return result.modified_count > 0

    @classmethod
    async def update_many(cls, filter_dict: Dict[str, Any], update_data: Dict[str, Any]) -> int:
        """Update multiple documents"""
        collection = await cls.get_collection()
        filter_dict["is_deleted"] = False
        update_data["updated_at"] = datetime.utcnow()

        result = await collection.update_many(filter_dict, {"$set": update_data})
        return result.modified_count

    @classmethod
    async def delete_by_id(cls, id: str) -> bool:
        """Soft delete document by ID"""
        return await cls.update_by_id(id, {"is_deleted": True})

    @classmethod
    async def delete_one(cls, filter_dict: Dict[str, Any]) -> bool:
        """Soft delete one document"""
        return await cls.update_one(filter_dict, {"is_deleted": True})

    @classmethod
    async def count(cls, filter_dict: Dict[str, Any] = None) -> int:
        """Count documents"""
        collection = await cls.get_collection()
        filter_dict = filter_dict or {}
        filter_dict["is_deleted"] = False
        return await collection.count_documents(filter_dict)