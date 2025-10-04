from pydantic import BaseModel, validator
from typing import Optional, Dict, Any, List
from datetime import datetime

class MessageCreate(BaseModel):
    receiver_id: str
    message: str
    message_type: str = "text"
    conversation_id: Optional[str] = None

    @validator('message')
    def validate_message(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Message cannot be empty')
        if len(v) > 2000:
            raise ValueError('Message too long (max 2000 characters)')
        return v.strip()

    @validator('message_type')
    def validate_message_type(cls, v):
        allowed_types = ['text', 'image', 'file', 'card']
        if v not in allowed_types:
            raise ValueError(f'Message type must be one of: {allowed_types}')
        return v

class CardMessage(BaseModel):
    receiver_id: str
    card_type: str
    card_data: Dict[str, Any]
    message: Optional[str] = ""

    @validator('card_type')
    def validate_card_type(cls, v):
        allowed_types = ['job_offer', 'proposal', 'contract', 'invoice']
        if v not in allowed_types:
            raise ValueError(f'Card type must be one of: {allowed_types}')
        return v

class MessageRead(BaseModel):
    message_id: str

class ConversationQuery(BaseModel):
    other_user_id: str
    limit: Optional[int] = 50
    offset: Optional[int] = 0

    @validator('limit')
    def validate_limit(cls, v):
        if v > 100:
            raise ValueError('Limit cannot exceed 100')
        return v

# Response schemas
class MessageResponse(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    message: str
    message_type: str
    is_read: bool
    created_at: datetime
    conversation_id: Optional[str] = None

class ConversationResponse(BaseModel):
    other_user_id: str
    latest_message: MessageResponse
    unread_count: int
    last_activity: datetime