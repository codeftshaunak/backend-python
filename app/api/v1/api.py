from fastapi import APIRouter
from app.api.v1.endpoints import auth, payment, message, user, upload

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(payment.router, prefix="/payment", tags=["payments"])
api_router.include_router(message.router, prefix="/message", tags=["messages"])
api_router.include_router(user.router, prefix="/user", tags=["users"])
api_router.include_router(upload.router, prefix="/upload", tags=["file-upload"])