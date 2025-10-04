from typing import Dict, Any
from app.core.logging import logger
from app.models.message import MessageModel

class ChatHandler:
    @staticmethod
    async def handle_message(sio, sid: str, data: Dict[str, Any], socket_manager):
        try:
            user_id = socket_manager.get_socket_user(sid)
            if not user_id:
                logger.warning(f"Message from unauthenticated socket: {sid}")
                return

            # Create message in database
            message_data = {
                "sender_id": user_id,
                "receiver_id": data.get("receiver_id"),
                "message": data.get("message"),
                "message_type": data.get("message_type", "text"),
                "conversation_id": data.get("conversation_id")
            }

            message = await MessageModel.create_message(message_data)

            # Emit to receiver
            receiver_id = data.get("receiver_id")
            if receiver_id:
                await socket_manager.emit_to_user(
                    receiver_id,
                    "new_message",
                    {
                        "message_id": str(message["_id"]),
                        "sender_id": user_id,
                        "message": data.get("message"),
                        "timestamp": message["created_at"].isoformat(),
                        "conversation_id": data.get("conversation_id")
                    }
                )

            # Emit confirmation to sender
            await sio.emit("message_sent", {
                "message_id": str(message["_id"]),
                "status": "delivered"
            }, room=sid)

            logger.info(f"Message sent from {user_id} to {receiver_id}")

        except Exception as e:
            logger.error(f"Error handling chat message: {e}")
            await sio.emit("message_error", {"error": str(e)}, room=sid)

    @staticmethod
    async def handle_card_message(sio, sid: str, data: Dict[str, Any], socket_manager):
        try:
            user_id = socket_manager.get_socket_user(sid)
            if not user_id:
                return

            # Handle card-specific message (job offers, proposals, etc.)
            card_data = {
                "sender_id": user_id,
                "receiver_id": data.get("receiver_id"),
                "card_type": data.get("card_type"),
                "card_data": data.get("card_data"),
                "message": data.get("message", "")
            }

            message = await MessageModel.create_card_message(card_data)

            # Emit to receiver
            receiver_id = data.get("receiver_id")
            if receiver_id:
                await socket_manager.emit_to_user(
                    receiver_id,
                    "new_card_message",
                    {
                        "message_id": str(message["_id"]),
                        "sender_id": user_id,
                        "card_type": data.get("card_type"),
                        "card_data": data.get("card_data"),
                        "message": data.get("message"),
                        "timestamp": message["created_at"].isoformat()
                    }
                )

            logger.info(f"Card message sent from {user_id} to {receiver_id}")

        except Exception as e:
            logger.error(f"Error handling card message: {e}")

    @staticmethod
    async def handle_message_read(sio, sid: str, data: Dict[str, Any], socket_manager):
        try:
            message_id = data.get("message_id")
            user_id = socket_manager.get_socket_user(sid)

            if message_id and user_id:
                # Update message as read
                await MessageModel.mark_as_read(message_id)

                # Emit read confirmation
                await sio.emit("message_read_update", {
                    "message_id": message_id,
                    "user_id": user_id
                }, room=sid)

                logger.info(f"Message {message_id} marked as read by {user_id}")

        except Exception as e:
            logger.error(f"Error handling message read: {e}")