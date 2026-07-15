from openai import OpenAI
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


def get_openai_client() -> OpenAI | None:
    if not settings.openai_api_key:
        logger.warning("OpenAI API key not configured")
        return None
    return OpenAI(api_key=settings.openai_api_key)


def generate_embedding(text: str) -> list[float]:
    client = get_openai_client()
    if not client:
        return [0.0] * 1536
    response = client.embeddings.create(
        model=settings.openai_embedding_model,
        input=text,
    )
    return response.data[0].embedding


def generate_embeddings_batch(texts: list[str]) -> list[list[float]]:
    client = get_openai_client()
    if not client:
        return [[0.0] * 1536 for _ in texts]
    response = client.embeddings.create(
        model=settings.openai_embedding_model,
        input=texts,
    )
    return [item.embedding for item in response.data]
