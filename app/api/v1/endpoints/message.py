from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.schemas.message import (
    MessageCreate, CardMessage, MessageRead, ConversationQuery,
    MessageResponse, ConversationResponse
)
from app.models.message import MessageModel
from app.websocket.manager import socket_manager
from app.core.security import get_current_user
from app.core.logging import logger

router = APIRouter()

@router.post("/send")
async def send_message(
    message_data: MessageCreate,
    current_user: dict = Depends(get_current_user)
):
    """Send a message"""
    try:
        # Create message
        message_dict = {
            "sender_id": current_user["id"],
            "receiver_id": message_data.receiver_id,
            "message": message_data.message,
            "message_type": message_data.message_type,
            "conversation_id": message_data.conversation_id
        }

        message = await MessageModel.create_message(message_dict)

        # Emit via Socket.IO if user is online
        if socket_manager.sio:
            await socket_manager.emit_to_user(
                message_data.receiver_id,
                "new_message",
                {
                    "message_id": str(message["_id"]),
                    "sender_id": current_user["id"],
                    "message": message_data.message,
                    "message_type": message_data.message_type,
                    "timestamp": message["created_at"].isoformat(),
                    "conversation_id": message_data.conversation_id
                }
            )

        logger.info(f"Message sent from {current_user['id']} to {message_data.receiver_id}")
        return {
            "success": True,
            "message_id": str(message["_id"]),
            "created_at": message["created_at"].isoformat()
        }

    except Exception as e:
        logger.error(f"Send message failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )

@router.post("/send-card")
async def send_card_message(
    card_data: CardMessage,
    current_user: dict = Depends(get_current_user)
):
    """Send a card message (job offers, proposals, etc.)"""
    try:
        message_dict = {
            "sender_id": current_user["id"],
            "receiver_id": card_data.receiver_id,
            "message": card_data.message,
            "message_type": "card",
            "card_type": card_data.card_type,
            "card_data": card_data.card_data
        }

        message = await MessageModel.create_card_message(message_dict)

        # Emit via Socket.IO
        if socket_manager.sio:
            await socket_manager.emit_to_user(
                card_data.receiver_id,
                "new_card_message",
                {
                    "message_id": str(message["_id"]),
                    "sender_id": current_user["id"],
                    "card_type": card_data.card_type,
                    "card_data": card_data.card_data,
                    "message": card_data.message,
                    "timestamp": message["created_at"].isoformat()
                }
            )

        logger.info(f"Card message sent from {current_user['id']} to {card_data.receiver_id}")
        return {
            "success": True,
            "message_id": str(message["_id"]),
            "created_at": message["created_at"].isoformat()
        }

    except Exception as e:
        logger.error(f"Send card message failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send card message"
        )

@router.post("/mark-read")
async def mark_message_read(
    read_data: MessageRead,
    current_user: dict = Depends(get_current_user)
):
    """Mark message as read"""
    try:
        success = await MessageModel.mark_as_read(read_data.message_id)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )

        # Emit read confirmation via Socket.IO
        if socket_manager.sio:
            user_socket = socket_manager.get_user_socket(current_user["id"])
            if user_socket:
                await socket_manager.sio.emit(
                    "message_read_update",
                    {
                        "message_id": read_data.message_id,
                        "user_id": current_user["id"]
                    },
                    room=user_socket
                )

        logger.info(f"Message {read_data.message_id} marked as read by {current_user['id']}")
        return {"success": True, "message": "Message marked as read"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Mark message read failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark message as read"
        )

@router.get("/conversation/{other_user_id}")
async def get_conversation(
    other_user_id: str,
    limit: int = 50,
    offset: int = 0,
    current_user: dict = Depends(get_current_user)
):
    """Get conversation with another user"""
    try:
        messages = await MessageModel.get_conversation(
            current_user["id"],
            other_user_id,
            limit=limit,
            offset=offset
        )

        # Format messages for response
        formatted_messages = []
        for message in messages:
            formatted_messages.append({
                "id": str(message["_id"]),
                "sender_id": message["sender_id"],
                "receiver_id": message["receiver_id"],
                "message": message["message"],
                "message_type": message["message_type"],
                "is_read": message["is_read"],
                "created_at": message["created_at"].isoformat(),
                "card_type": message.get("card_type"),
                "card_data": message.get("card_data")
            })

        return {
            "success": True,
            "messages": formatted_messages,
            "total": len(formatted_messages)
        }

    except Exception as e:
        logger.error(f"Get conversation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversation"
        )

@router.get("/conversations")
async def get_user_conversations(current_user: dict = Depends(get_current_user)):
    """Get all conversations for current user"""
    try:
        conversations = await MessageModel.get_user_conversations(current_user["id"])

        # Format conversations for response
        formatted_conversations = []
        for conv in conversations:
            latest_message = conv["latest_message"]
            formatted_conversations.append({
                "other_user_id": conv["_id"],
                "latest_message": {
                    "id": str(latest_message["_id"]),
                    "message": latest_message["message"],
                    "message_type": latest_message["message_type"],
                    "sender_id": latest_message["sender_id"],
                    "created_at": latest_message["created_at"].isoformat()
                },
                "unread_count": conv["unread_count"],
                "last_activity": latest_message["created_at"].isoformat()
            })

        return {
            "success": True,
            "conversations": formatted_conversations
        }

    except Exception as e:
        logger.error(f"Get conversations failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversations"
        )

@router.post("/conversation/{other_user_id}/mark-read")
async def mark_conversation_read(
    other_user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Mark all messages in conversation as read"""
    try:
        count = await MessageModel.mark_conversation_read(
            current_user["id"],
            other_user_id
        )

        logger.info(f"Marked {count} messages as read in conversation")
        return {
            "success": True,
            "message": f"Marked {count} messages as read"
        }

    except Exception as e:
        logger.error(f"Mark conversation read failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark conversation as read"
        )