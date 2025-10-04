import socketio
from typing import Dict, Set
from app.core.logging import logger
from app.websocket.handlers.chat import ChatHandler
from app.websocket.handlers.notifications import NotificationHandler

class SocketManager:
    def __init__(self):
        self.sio: socketio.AsyncServer = None
        self.connected_users: Dict[str, str] = {}  # user_id -> socket_id
        self.user_sockets: Dict[str, str] = {}     # socket_id -> user_id

    def init_socketio(self, sio: socketio.AsyncServer):
        self.sio = sio
        self.register_events()

    def register_events(self):
        @self.sio.event
        async def connect(sid, environ, auth):
            logger.info(f"Socket connected: {sid}")
            await self.handle_connect(sid, auth)

        @self.sio.event
        async def disconnect(sid):
            logger.info(f"Socket disconnected: {sid}")
            await self.handle_disconnect(sid)

        @self.sio.event
        async def chat_message(sid, data):
            await ChatHandler.handle_message(self.sio, sid, data, self)

        @self.sio.event
        async def card_message(sid, data):
            await ChatHandler.handle_card_message(self.sio, sid, data, self)

        @self.sio.event
        async def message_read(sid, data):
            await ChatHandler.handle_message_read(self.sio, sid, data, self)

        @self.sio.event
        async def join_room(sid, data):
            room = data.get('room')
            if room:
                await self.sio.enter_room(sid, room)
                logger.info(f"Socket {sid} joined room {room}")

        @self.sio.event
        async def leave_room(sid, data):
            room = data.get('room')
            if room:
                await self.sio.leave_room(sid, room)
                logger.info(f"Socket {sid} left room {room}")

    async def handle_connect(self, sid: str, auth: dict):
        try:
            user_id = auth.get('user_id') if auth else None
            if user_id:
                # Store user connection
                self.connected_users[user_id] = sid
                self.user_sockets[sid] = user_id

                # Save to database (similar to Node.js version)
                from app.models.socket_connection import SocketModel
                await SocketModel.create_or_update_socket(sid, user_id)

                logger.info(f"User {user_id} connected with socket {sid}")
            else:
                logger.warning(f"Socket {sid} connected without user authentication")

        except Exception as e:
            logger.error(f"Error handling socket connection: {e}")

    async def handle_disconnect(self, sid: str):
        try:
            user_id = self.user_sockets.get(sid)
            if user_id:
                # Remove from memory
                self.connected_users.pop(user_id, None)
                self.user_sockets.pop(sid, None)

                # Update database
                from app.models.socket_connection import SocketModel
                await SocketModel.deactivate_socket(sid)

                logger.info(f"User {user_id} disconnected from socket {sid}")

        except Exception as e:
            logger.error(f"Error handling socket disconnection: {e}")

    async def emit_to_user(self, user_id: str, event: str, data: dict):
        """Emit event to specific user"""
        socket_id = self.connected_users.get(user_id)
        if socket_id:
            await self.sio.emit(event, data, room=socket_id)
            return True
        return False

    async def emit_to_room(self, room: str, event: str, data: dict):
        """Emit event to all users in a room"""
        await self.sio.emit(event, data, room=room)

    def get_user_socket(self, user_id: str) -> str:
        """Get socket ID for user"""
        return self.connected_users.get(user_id)

    def get_socket_user(self, socket_id: str) -> str:
        """Get user ID for socket"""
        return self.user_sockets.get(socket_id)

# Global socket manager instance
socket_manager = SocketManager()