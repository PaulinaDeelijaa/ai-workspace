import uuid
import os
import aiofiles
from fastapi import APIRouter, Depends, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.dependencies import get_current_active_user
from app.ai.service import AIService
from app.schemas import (
    ChatRequest, ChatResponse, DocumentChatRequest,
    ConversationResponse, MessageResponse, DocumentResponse,
)
from app.models import User, Message
from app.core.config import get_settings

router = APIRouter(prefix="/ai", tags=["AI"])
settings = get_settings()


@router.post("/chat")
async def chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    service = AIService(db)
    return StreamingResponse(
        service.chat_stream(current_user.id, data.message, data.conversation_id),
        media_type="text/event-stream",
    )


@router.post("/chat/sync", response_model=ChatResponse)
def chat_sync(
    data: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    response, conv_id = AIService(db).chat(current_user.id, data.message, data.conversation_id)
    return ChatResponse(response=response, conversation_id=conv_id)


@router.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return AIService(db).list_conversations(current_user.id)


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
def get_messages(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    conv = AIService(db).get_conversation(conversation_id, current_user.id)
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.created_at)
        .all()
    )
    return [MessageResponse.model_validate(m) for m in messages]


@router.post("/documents/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    project_id: uuid.UUID = Query(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    allowed_types = {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
    }
    if file.content_type not in allowed_types:
        from app.core.exceptions import AppException
        raise AppException("Unsupported file type. Allowed: PDF, DOCX, TXT", 400, "INVALID_FILE_TYPE")
    os.makedirs(settings.upload_dir, exist_ok=True)
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename or "file")[1]
    file_path = os.path.join(settings.upload_dir, f"{file_id}{ext}")
    content = await file.read()
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    doc = AIService(db).upload_document(
        current_user.id, project_id, file.filename or "file",
        file_path, file.content_type or "text/plain", len(content),
    )
    return doc


@router.post("/document-chat")
def document_chat(
    data: DocumentChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    response = AIService(db).document_chat(current_user.id, data.project_id, data.message)
    return {"response": response}
