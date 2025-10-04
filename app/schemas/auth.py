from pydantic import BaseModel, EmailStr, validator
from typing import Optional
import re

class UserSignUp(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: int  # 1=client, 2=freelancer, 3=admin
    username: Optional[str] = None
    remember_me: Optional[bool] = False

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Za-z]', v):
            raise ValueError('Password must contain at least one letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        return v

    @validator('role')
    def validate_role(cls, v):
        if v not in [1, 2, 3]:
            raise ValueError('Role must be 1 (client), 2 (freelancer), or 3 (admin)')
        return v

class UserSignIn(BaseModel):
    email: EmailStr
    password: str
    remember_me: Optional[bool] = False

class EmailVerification(BaseModel):
    email: EmailStr
    verification_code: str

class ResendEmailVerification(BaseModel):
    email: EmailStr

class ForgotPassword(BaseModel):
    email: EmailStr

class ChangePassword(BaseModel):
    old_password: str
    new_password: str

    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

class ResetPassword(BaseModel):
    new_password: str
    reset_token: str

    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v

# Response schemas
class UserResponse(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    role: int
    username: Optional[str] = None
    is_email_verified: bool = False

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse