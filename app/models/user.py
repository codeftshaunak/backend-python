from typing import Optional, Dict, Any, List
from app.models.base import BaseModel

class UserModel(BaseModel):
    collection_name = "users"

    @classmethod
    async def create_user(cls, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user"""
        return await cls.create(user_data)

    @classmethod
    async def find_by_email(cls, email: str) -> Optional[Dict[str, Any]]:
        """Find user by email"""
        return await cls.find_one({"email": email})

    @classmethod
    async def find_by_username(cls, username: str) -> Optional[Dict[str, Any]]:
        """Find user by username"""
        return await cls.find_one({"username": username})

    @classmethod
    async def verify_email(cls, user_id: str) -> bool:
        """Mark user email as verified"""
        return await cls.update_by_id(user_id, {
            "is_email_verified": True,
            "email_verification_token": None
        })

    @classmethod
    async def update_password(cls, user_id: str, new_password_hash: str) -> bool:
        """Update user password"""
        return await cls.update_by_id(user_id, {"password": new_password_hash})

    @classmethod
    async def update_profile(cls, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """Update user profile"""
        return await cls.update_by_id(user_id, profile_data)

    @classmethod
    async def get_users_by_role(cls, role: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get users by role"""
        return await cls.find_many({"role": role}, limit=limit)

    @classmethod
    async def search_freelancers(
        cls,
        skills: List[str] = None,
        location: str = None,
        min_rate: float = None,
        max_rate: float = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search freelancers with filters"""
        filter_dict = {"role": 2}  # Freelancer role

        if skills:
            filter_dict["skills"] = {"$in": skills}
        if location:
            filter_dict["location"] = {"$regex": location, "$options": "i"}
        if min_rate:
            filter_dict["hourly_rate"] = {"$gte": min_rate}
        if max_rate:
            if "hourly_rate" in filter_dict:
                filter_dict["hourly_rate"]["$lte"] = max_rate
            else:
                filter_dict["hourly_rate"] = {"$lte": max_rate}

        return await cls.find_many(filter_dict, limit=limit)