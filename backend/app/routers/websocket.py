import uuid
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.websocket.manager import manager
from app.auth.security import decode_token
from app.db.session import SessionLocal
from app.models import User

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/{workspace_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    workspace_id: str,
    token: str = Query(...),
):
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=4001, reason="Unauthorized")
        return

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == uuid.UUID(payload["sub"])).first()
        if not user or not user.is_active:
            await websocket.close(code=4001, reason="Unauthorized")
            return

        user_id = str(user.id)
        await manager.connect(websocket, workspace_id, user_id)

        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                event = message.get("event")
                if event == "typing":
                    await manager.handle_typing(
                        workspace_id, user_id,
                        message.get("task_id", ""),
                        message.get("is_typing", False),
                    )
        except WebSocketDisconnect:
            manager.disconnect(workspace_id, user_id)
            await manager.broadcast(workspace_id, {
                "event": "user_offline",
                "data": {"user_id": user_id},
            })
    finally:
        db.close()
