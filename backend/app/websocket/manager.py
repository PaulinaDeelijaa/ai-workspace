import json
import uuid
from typing import Any
from fastapi import WebSocket
from app.core.logging import logger


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, dict[str, WebSocket]] = {}
        self.user_presence: dict[str, set[str]] = {}
        self.typing_users: dict[str, dict[str, str]] = {}

    async def connect(self, websocket: WebSocket, workspace_id: str, user_id: str) -> None:
        await websocket.accept()
        if workspace_id not in self.active_connections:
            self.active_connections[workspace_id] = {}
        self.active_connections[workspace_id][user_id] = websocket
        if workspace_id not in self.user_presence:
            self.user_presence[workspace_id] = set()
        self.user_presence[workspace_id].add(user_id)
        await self.broadcast(workspace_id, {
            "event": "user_online",
            "data": {"user_id": user_id, "online_users": list(self.user_presence[workspace_id])},
        }, exclude_user=user_id)

    def disconnect(self, workspace_id: str, user_id: str) -> None:
        if workspace_id in self.active_connections:
            self.active_connections[workspace_id].pop(user_id, None)
        if workspace_id in self.user_presence:
            self.user_presence[workspace_id].discard(user_id)

    async def broadcast(
        self, workspace_id: str, message: dict[str, Any], exclude_user: str | None = None,
    ) -> None:
        connections = self.active_connections.get(workspace_id, {})
        for uid, ws in list(connections.items()):
            if uid == exclude_user:
                continue
            try:
                await ws.send_json(message)
            except Exception as e:
                logger.warning("Failed to send WS message to %s: %s", uid, str(e))
                self.disconnect(workspace_id, uid)

    async def send_personal(self, workspace_id: str, user_id: str, message: dict[str, Any]) -> None:
        ws = self.active_connections.get(workspace_id, {}).get(user_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(workspace_id, user_id)

    async def handle_typing(self, workspace_id: str, user_id: str, task_id: str, is_typing: bool) -> None:
        if workspace_id not in self.typing_users:
            self.typing_users[workspace_id] = {}
        if is_typing:
            self.typing_users[workspace_id][user_id] = task_id
        else:
            self.typing_users[workspace_id].pop(user_id, None)
        await self.broadcast(workspace_id, {
            "event": "typing_indicator",
            "data": {"user_id": user_id, "task_id": task_id, "is_typing": is_typing},
        }, exclude_user=user_id)

    async def notify_task_updated(self, workspace_id: str, task_data: dict) -> None:
        await self.broadcast(workspace_id, {"event": "task_updated", "data": task_data})

    async def notify_comment_created(self, workspace_id: str, comment_data: dict) -> None:
        await self.broadcast(workspace_id, {"event": "comment_created", "data": comment_data})

    async def notify_notification(self, workspace_id: str, user_id: str, notification_data: dict) -> None:
        await self.send_personal(workspace_id, user_id, {
            "event": "notification_created",
            "data": notification_data,
        })


manager = ConnectionManager()
