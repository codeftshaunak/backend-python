from typing import Optional, Dict, Any, List
from app.models.base import BaseModel

class MessageModel(BaseModel):
    collection_name = "messages"

    @classmethod
    async def create_message(cls, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new message"""
        message_data.update({
            "is_read": False,
            "message_type": message_data.get("message_type", "text")
        })
        return await cls.create(message_data)

    @classmethod
    async def create_card_message(cls, card_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a card message (job offers, proposals, etc.)"""
        card_data.update({
            "is_read": False,
            "message_type": "card"
        })
        return await cls.create(card_data)

    @classmethod
    async def mark_as_read(cls, message_id: str) -> bool:
        """Mark message as read"""
        return await cls.update_by_id(message_id, {"is_read": True})

    @classmethod
    async def get_conversation(
        cls,
        user1_id: str,
        user2_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get conversation between two users"""
        filter_dict = {
            "$or": [
                {"sender_id": user1_id, "receiver_id": user2_id},
                {"sender_id": user2_id, "receiver_id": user1_id}
            ]
        }

        return await cls.find_many(
            filter_dict,
            limit=limit,
            skip=offset,
            sort={"created_at": -1}
        )

    @classmethod
    async def get_user_conversations(cls, user_id: str) -> List[Dict[str, Any]]:
        """Get all conversations for a user"""
        collection = await cls.get_collection()

        pipeline = [
            {
                "$match": {
                    "$or": [
                        {"sender_id": user_id},
                        {"receiver_id": user_id}
                    ],
                    "is_deleted": False
                }
            },
            {
                "$sort": {"created_at": -1}
            },
            {
                "$group": {
                    "_id": {
                        "$cond": [
                            {"$eq": ["$sender_id", user_id]},
                            "$receiver_id",
                            "$sender_id"
                        ]
                    },
                    "latest_message": {"$first": "$$ROOT"},
                    "unread_count": {
                        "$sum": {
                            "$cond": [
                                {
                                    "$and": [
                                        {"$eq": ["$receiver_id", user_id]},
                                        {"$eq": ["$is_read", False]}
                                    ]
                                },
                                1,
                                0
                            ]
                        }
                    }
                }
            }
        ]

        cursor = collection.aggregate(pipeline)
        return await cursor.to_list(length=None)

    @classmethod
    async def mark_conversation_read(cls, user_id: str, other_user_id: str) -> int:
        """Mark all messages in conversation as read"""
        return await cls.update_many(
            {
                "sender_id": other_user_id,
                "receiver_id": user_id,
                "is_read": False
            },
            {"is_read": True}
        )