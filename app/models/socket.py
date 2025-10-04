from typing import Optional, Dict, Any
from app.models.base import BaseModel

class SocketModel(BaseModel):
    collection_name = "sockets"

    @classmethod
    async def create_or_update_socket(cls, socket_id: str, user_id: str) -> Dict[str, Any]:
        """Create or update socket connection"""
        existing = await cls.find_one({"socket_id": socket_id})

        if existing:
            await cls.update_by_id(str(existing["_id"]), {
                "user_id": user_id,
                "status": 1
            })
            return existing
        else:
            return await cls.create({
                "socket_id": socket_id,
                "user_id": user_id,
                "status": 1
            })

    @classmethod
    async def deactivate_socket(cls, socket_id: str) -> bool:
        """Deactivate socket connection"""
        return await cls.update_one(
            {"socket_id": socket_id},
            {"status": 0}
        )

    @classmethod
    async def get_user_socket(cls, user_id: str) -> Optional[Dict[str, Any]]:
        """Get active socket for user"""
        return await cls.find_one({
            "user_id": user_id,
            "status": 1
        })

    @classmethod
    async def cleanup_inactive_sockets(cls) -> int:
        """Clean up inactive sockets"""
        return await cls.update_many(
            {"status": 0},
            {"is_deleted": True}
        )