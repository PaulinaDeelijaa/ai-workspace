import hashlib
import math
import re
from openai import OpenAI
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()

EMBEDDING_DIM = 1536


def get_openai_client() -> OpenAI | None:
    if not settings.openai_api_key:
        logger.warning("LLM API key not configured")
        return None
    kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return OpenAI(**kwargs)


def _local_embedding(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Deterministic bag-of-words hashing embedding.

    Used when the configured provider does not offer an embeddings endpoint
    (e.g. Groq). Quality is lower than a real model, but keeps RAG functional
    and free.
    """
    vector = [0.0] * dim
    tokens = re.findall(r"\w+", text.lower())
    if not tokens:
        return vector
    for token in tokens:
        digest = hashlib.md5(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign
    norm = math.sqrt(sum(v * v for v in vector))
    if norm > 0:
        vector = [v / norm for v in vector]
    return vector


def _use_openai_embeddings() -> bool:
    return settings.embeddings_enabled and not settings.openai_base_url and bool(settings.openai_api_key)


def generate_embedding(text: str) -> list[float]:
    if not _use_openai_embeddings():
        return _local_embedding(text)
    client = get_openai_client()
    if not client:
        return _local_embedding(text)
    try:
        response = client.embeddings.create(
            model=settings.openai_embedding_model,
            input=text,
        )
        return response.data[0].embedding
    except Exception as e:
        logger.warning("Embedding provider failed, using local fallback: %s", e)
        return _local_embedding(text)


def generate_embeddings_batch(texts: list[str]) -> list[list[float]]:
    if not _use_openai_embeddings():
        return [_local_embedding(t) for t in texts]
    client = get_openai_client()
    if not client:
        return [_local_embedding(t) for t in texts]
    try:
        response = client.embeddings.create(
            model=settings.openai_embedding_model,
            input=texts,
        )
        return [item.embedding for item in response.data]
    except Exception as e:
        logger.warning("Batch embedding provider failed, using local fallback: %s", e)
        return [_local_embedding(t) for t in texts]
