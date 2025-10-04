from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials
from app.schemas.auth import (
    UserSignUp, UserSignIn, EmailVerification, ResendEmailVerification,
    ForgotPassword, ChangePassword, ResetPassword, TokenResponse, UserResponse
)
from app.models.user import UserModel
from app.core.security import (
    create_access_token, verify_password, get_password_hash,
    get_current_user, get_admin_user
)
from app.core.logging import logger
from app.services.aws_service import aws_service
import uuid
from datetime import timedelta

router = APIRouter()

@router.post("/register", response_model=dict)
async def register_user(user_data: UserSignUp):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = await UserModel.find_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # Check username if provided
        if user_data.username:
            existing_username = await UserModel.find_by_username(user_data.username)
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )

        # Hash password
        hashed_password = get_password_hash(user_data.password)

        # Create user
        verification_token = str(uuid.uuid4())
        user_dict = {
            "email": user_data.email,
            "password": hashed_password,
            "first_name": user_data.first_name,
            "last_name": user_data.last_name,
            "role": user_data.role,
            "username": user_data.username,
            "is_email_verified": False,
            "email_verification_token": verification_token
        }

        new_user = await UserModel.create_user(user_dict)

        # Send verification email
        verification_link = f"http://localhost:8000/api/v1/auth/verify-email?token={verification_token}"
        await aws_service.send_email(
            user_data.email,
            "Verify your email",
            f"Click here to verify your email: {verification_link}"
        )

        logger.info(f"User registered successfully: {user_data.email}")
        return {
            "success": True,
            "message": "User registered successfully. Please check your email for verification.",
            "user_id": str(new_user["_id"])
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@router.post("/login", response_model=TokenResponse)
async def login_user(credentials: UserSignIn):
    """Authenticate user and return token"""
    try:
        # Find user
        user = await UserModel.find_by_email(credentials.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(credentials.password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Check if email is verified
        if not user.get("is_email_verified", False):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Please verify your email before logging in"
            )

        # Create token
        token_data = {
            "id": str(user["_id"]),
            "email": user["email"],
            "role": user["role"]
        }

        expires_delta = None if credentials.remember_me else timedelta(hours=24)
        access_token = create_access_token(token_data, expires_delta)

        user_response = UserResponse(
            id=str(user["_id"]),
            email=user["email"],
            first_name=user["first_name"],
            last_name=user["last_name"],
            role=user["role"],
            username=user.get("username"),
            is_email_verified=user.get("is_email_verified", False)
        )

        logger.info(f"User logged in successfully: {credentials.email}")
        return TokenResponse(access_token=access_token, user=user_response)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@router.post("/verify-email")
async def verify_email(verification: EmailVerification):
    """Verify user email"""
    try:
        user = await UserModel.find_one({
            "email": verification.email,
            "email_verification_token": verification.verification_code
        })

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid verification code"
            )

        # Mark email as verified
        await UserModel.verify_email(str(user["_id"]))

        logger.info(f"Email verified successfully: {verification.email}")
        return {"success": True, "message": "Email verified successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Email verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email verification failed"
        )

@router.post("/resend-verification")
async def resend_verification(request: ResendEmailVerification):
    """Resend email verification"""
    try:
        user = await UserModel.find_by_email(request.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if user.get("is_email_verified", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already verified"
            )

        # Generate new verification token
        verification_token = str(uuid.uuid4())
        await UserModel.update_by_id(
            str(user["_id"]),
            {"email_verification_token": verification_token}
        )

        # Send verification email
        verification_link = f"http://localhost:8000/api/v1/auth/verify-email?token={verification_token}"
        await aws_service.send_email(
            request.email,
            "Verify your email",
            f"Click here to verify your email: {verification_link}"
        )

        return {"success": True, "message": "Verification email sent"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resend verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resend verification email"
        )

@router.post("/change-password")
async def change_password(
    password_data: ChangePassword,
    current_user: dict = Depends(get_current_user)
):
    """Change user password"""
    try:
        user = await UserModel.find_by_id(current_user["id"])
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Verify old password
        if not verify_password(password_data.old_password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )

        # Hash new password
        new_password_hash = get_password_hash(password_data.new_password)

        # Update password
        await UserModel.update_password(current_user["id"], new_password_hash)

        logger.info(f"Password changed for user: {current_user['id']}")
        return {"success": True, "message": "Password changed successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password change failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password change failed"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    try:
        user = await UserModel.find_by_id(current_user["id"])
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return UserResponse(
            id=str(user["_id"]),
            email=user["email"],
            first_name=user["first_name"],
            last_name=user["last_name"],
            role=user["role"],
            username=user.get("username"),
            is_email_verified=user.get("is_email_verified", False)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user info failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user information"
        )