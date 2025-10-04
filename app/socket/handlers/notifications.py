from typing import Dict, Any
from app.core.logging import logger

class NotificationHandler:
    @staticmethod
    async def send_notification(socket_manager, user_id: str, notification_data: Dict[str, Any]):
        """Send notification to specific user"""
        try:
            await socket_manager.emit_to_user(
                user_id,
                "notification",
                notification_data
            )
            logger.info(f"Notification sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False

    @staticmethod
    async def broadcast_notification(socket_manager, room: str, notification_data: Dict[str, Any]):
        """Broadcast notification to all users in a room"""
        try:
            await socket_manager.emit_to_room(
                room,
                "notification",
                notification_data
            )
            logger.info(f"Notification broadcasted to room {room}")
            return True
        except Exception as e:
            logger.error(f"Error broadcasting notification: {e}")
            return False