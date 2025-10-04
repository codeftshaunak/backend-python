from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from app.models.user import UserModel
from app.core.security import get_current_user, get_admin_user
from app.core.logging import logger

router = APIRouter()

@router.get("/profile")
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    try:
        user = await UserModel.find_by_id(current_user["id"])
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Remove sensitive data
        user.pop("password", None)
        user.pop("email_verification_token", None)

        # Convert ObjectId to string
        user["_id"] = str(user["_id"])

        return {"success": True, "user": user}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user profile failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user profile"
        )

@router.get("/{user_id}")
async def get_user_by_id(user_id: str):
    """Get user by ID (public profile)"""
    try:
        user = await UserModel.find_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Return only public information
        public_user = {
            "_id": str(user["_id"]),
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "username": user.get("username"),
            "role": user["role"],
            "profile_image": user.get("profile_image"),
            "bio": user.get("bio"),
            "skills": user.get("skills", []),
            "hourly_rate": user.get("hourly_rate"),
            "location": user.get("location"),
            "rating": user.get("rating"),
            "completed_jobs": user.get("completed_jobs", 0)
        }

        return {"success": True, "user": public_user}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user by ID failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user"
        )

@router.put("/profile")
async def update_user_profile(
    profile_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    try:
        # Remove fields that shouldn't be updated directly
        forbidden_fields = ["password", "email", "role", "_id", "created_at", "updated_at"]
        for field in forbidden_fields:
            profile_data.pop(field, None)

        success = await UserModel.update_profile(current_user["id"], profile_data)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        logger.info(f"Profile updated for user: {current_user['id']}")
        return {"success": True, "message": "Profile updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update profile failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )

@router.get("/search/freelancers")
async def search_freelancers(
    skills: Optional[str] = None,
    location: Optional[str] = None,
    min_rate: Optional[float] = None,
    max_rate: Optional[float] = None,
    limit: int = 20
):
    """Search freelancers"""
    try:
        # Parse skills if provided
        skills_list = skills.split(",") if skills else None

        freelancers = await UserModel.search_freelancers(
            skills=skills_list,
            location=location,
            min_rate=min_rate,
            max_rate=max_rate,
            limit=limit
        )

        # Format response - remove sensitive data
        formatted_freelancers = []
        for freelancer in freelancers:
            public_freelancer = {
                "_id": str(freelancer["_id"]),
                "first_name": freelancer["first_name"],
                "last_name": freelancer["last_name"],
                "username": freelancer.get("username"),
                "profile_image": freelancer.get("profile_image"),
                "bio": freelancer.get("bio"),
                "skills": freelancer.get("skills", []),
                "hourly_rate": freelancer.get("hourly_rate"),
                "location": freelancer.get("location"),
                "rating": freelancer.get("rating"),
                "completed_jobs": freelancer.get("completed_jobs", 0),
                "portfolio": freelancer.get("portfolio", [])
            }
            formatted_freelancers.append(public_freelancer)

        return {
            "success": True,
            "freelancers": formatted_freelancers,
            "total": len(formatted_freelancers)
        }

    except Exception as e:
        logger.error(f"Search freelancers failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search freelancers"
        )

@router.get("/list/all")
async def get_user_list(
    role: Optional[int] = None,
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get list of users (authenticated endpoint)"""
    try:
        if role:
            users = await UserModel.get_users_by_role(role, limit)
        else:
            users = await UserModel.find_many(limit=limit)

        # Format response - remove sensitive data
        formatted_users = []
        for user in users:
            public_user = {
                "_id": str(user["_id"]),
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "email": user["email"],
                "username": user.get("username"),
                "role": user["role"],
                "is_email_verified": user.get("is_email_verified", False),
                "created_at": user["created_at"].isoformat(),
                "last_login": user.get("last_login")
            }
            formatted_users.append(public_user)

        return {
            "success": True,
            "users": formatted_users,
            "total": len(formatted_users)
        }

    except Exception as e:
        logger.error(f"Get user list failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user list"
        )

@router.get("/admin/users")
async def get_all_users_admin(
    limit: int = 100,
    current_user: dict = Depends(get_admin_user)
):
    """Get all users (admin only)"""
    try:
        users = await UserModel.find_many(limit=limit)

        # Format response with more details for admin
        formatted_users = []
        for user in users:
            admin_user = {
                "_id": str(user["_id"]),
                "email": user["email"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "username": user.get("username"),
                "role": user["role"],
                "is_email_verified": user.get("is_email_verified", False),
                "status": user["status"],
                "created_at": user["created_at"].isoformat(),
                "updated_at": user["updated_at"].isoformat(),
                "last_login": user.get("last_login")
            }
            formatted_users.append(admin_user)

        return {
            "success": True,
            "users": formatted_users,
            "total": len(formatted_users)
        }

    except Exception as e:
        logger.error(f"Admin get users failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get users"
        )