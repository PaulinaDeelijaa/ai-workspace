import uuid
import json
from typing import AsyncGenerator
from openai import OpenAI
from sqlalchemy.orm import Session
from app.ai.embeddings import generate_embedding
from app.ai.prompts import SYSTEM_PROMPT, DOCUMENT_CHAT_PROMPT
from app.ai.rag import search_similar_chunks, process_document
from app.models import Conversation, Message, Document, AIUsageLog
from app.models.enums import MessageRole
from app.core.config import get_settings
from app.core.logging import logger
from app.core.exceptions import NotFoundError

settings = get_settings()

COST_PER_1K_TOKENS = {
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "text-embedding-3-small": {"input": 0.00002, "output": 0},
}


def build_llm_client() -> OpenAI | None:
    if not settings.openai_api_key:
        return None
    kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return OpenAI(**kwargs)


class AIService:
    def __init__(self, db: Session):
        self.db = db
        self.client = build_llm_client()

    def create_conversation(self, user_id: uuid.UUID, workspace_id: uuid.UUID | None = None, title: str = "New Conversation") -> Conversation:
        conv = Conversation(title=title, user_id=user_id, workspace_id=workspace_id)
        self.db.add(conv)
        self.db.commit()
        self.db.refresh(conv)
        return conv

    def list_conversations(self, user_id: uuid.UUID) -> list[Conversation]:
        return (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .all()
        )

    def get_conversation(self, conversation_id: uuid.UUID, user_id: uuid.UUID) -> Conversation:
        conv = (
            self.db.query(Conversation)
            .filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
            .first()
        )
        if not conv:
            raise NotFoundError("Conversation")
        return conv

    def chat(self, user_id: uuid.UUID, message: str, conversation_id: uuid.UUID | None = None) -> tuple[str, uuid.UUID]:
        if conversation_id:
            conv = self.get_conversation(conversation_id, user_id)
        else:
            conv = self.create_conversation(user_id, title=message[:50])

        user_msg = Message(content=message, role=MessageRole.USER, conversation_id=conv.id)
        self.db.add(user_msg)

        history = (
            self.db.query(Message)
            .filter(Message.conversation_id == conv.id)
            .order_by(Message.created_at)
            .limit(20)
            .all()
        )
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role.value, "content": msg.content})
        messages.append({"role": "user", "content": message})

        if not self.client:
            response_text = "AI service is not configured. Please set OPENAI_API_KEY."
            tokens = 0
        else:
            try:
                response = self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=messages,
                )
                response_text = response.choices[0].message.content or ""
                tokens = response.usage.total_tokens if response.usage else 0
                self._log_usage(user_id, "chat", settings.openai_model, response.usage)
            except Exception as e:
                response_text = self._friendly_ai_error(e)
                tokens = 0

        assistant_msg = Message(
            content=response_text, role=MessageRole.ASSISTANT,
            conversation_id=conv.id, tokens_used=tokens,
        )
        self.db.add(assistant_msg)
        self.db.commit()
        return response_text, conv.id

    async def chat_stream(
        self, user_id: uuid.UUID, message: str, conversation_id: uuid.UUID | None = None,
    ) -> AsyncGenerator[str, None]:
        if conversation_id:
            conv = self.get_conversation(conversation_id, user_id)
        else:
            conv = self.create_conversation(user_id, title=message[:50])

        user_msg = Message(content=message, role=MessageRole.USER, conversation_id=conv.id)
        self.db.add(user_msg)
        self.db.commit()

        history = (
            self.db.query(Message)
            .filter(Message.conversation_id == conv.id)
            .order_by(Message.created_at)
            .limit(20)
            .all()
        )
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role.value, "content": msg.content})
        messages.append({"role": "user", "content": message})

        full_response = ""
        if not self.client:
            full_response = "AI service is not configured."
            yield f"data: {json.dumps({'content': full_response, 'done': True, 'conversation_id': str(conv.id)})}\n\n"
            return

        try:
            stream = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                yield f"data: {json.dumps({'content': delta, 'done': False})}\n\n"
        except Exception as e:
            full_response = self._friendly_ai_error(e)
            yield f"data: {json.dumps({'content': full_response, 'done': False})}\n\n"

        assistant_msg = Message(
            content=full_response, role=MessageRole.ASSISTANT, conversation_id=conv.id,
        )
        self.db.add(assistant_msg)
        self.db.commit()
        yield f"data: {json.dumps({'content': '', 'done': True, 'conversation_id': str(conv.id)})}\n\n"

    def document_chat(self, user_id: uuid.UUID, project_id: uuid.UUID, message: str) -> str:
        query_embedding = generate_embedding(message)
        chunks = search_similar_chunks(self.db, query_embedding, project_id)
        context = "\n\n".join(c.content for c in chunks)

        if not self.client:
            return "AI service is not configured."

        messages = [
            {"role": "system", "content": DOCUMENT_CHAT_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {message}"},
        ]
        try:
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
            )
            self._log_usage(user_id, "document-chat", settings.openai_model, response.usage)
            return response.choices[0].message.content or ""
        except Exception as e:
            return self._friendly_ai_error(e)

    @staticmethod
    def _friendly_ai_error(error: Exception) -> str:
        from openai import RateLimitError, AuthenticationError, APIError
        if isinstance(error, RateLimitError):
            return (
                "The AI request could not be completed: your OpenAI account has no "
                "available quota. Add billing credit at platform.openai.com to enable AI responses."
            )
        if isinstance(error, AuthenticationError):
            return "The AI request failed: the OpenAI API key is invalid. Please check OPENAI_API_KEY."
        if isinstance(error, APIError):
            return f"The AI service returned an error: {getattr(error, 'message', str(error))}"
        logger.exception("Unexpected AI error: %s", error)
        return "The AI request failed due to an unexpected error. Please try again later."

    def upload_document(
        self, user_id: uuid.UUID, project_id: uuid.UUID,
        filename: str, file_path: str, content_type: str, file_size: int,
    ) -> Document:
        doc = Document(
            filename=filename, content_type=content_type, file_path=file_path,
            file_size=file_size, project_id=project_id, uploaded_by_id=user_id,
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        process_document(self.db, doc.id)
        return doc

    def _log_usage(self, user_id: uuid.UUID, endpoint: str, model: str, usage) -> None:
        if not usage:
            return
        costs = COST_PER_1K_TOKENS.get(model, {"input": 0.001, "output": 0.002})
        estimated_cost = (
            (usage.prompt_tokens / 1000) * costs["input"]
            + (usage.completion_tokens / 1000) * costs["output"]
        )
        log = AIUsageLog(
            user_id=user_id, endpoint=endpoint, model=model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            estimated_cost=estimated_cost,
        )
        self.db.add(log)
        self.db.commit()
