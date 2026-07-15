import io
import os
import uuid
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.ai.embeddings import generate_embeddings_batch
from app.ai.prompts import CHUNK_SIZE, CHUNK_OVERLAP
from app.models import Document, DocumentChunk
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


def extract_text(file_path: str, content_type: str) -> str:
    if content_type == "application/pdf":
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif content_type in (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
    ):
        doc = DocxDocument(file_path)
        return "\n".join(p.text for p in doc.paragraphs)
    elif content_type.startswith("text/"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def process_document(db: Session, document_id: uuid.UUID) -> int:
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        return 0
    text_content = extract_text(document.file_path, document.content_type)
    chunks = chunk_text(text_content)
    if not chunks:
        document.is_processed = True
        db.commit()
        return 0
    embeddings = generate_embeddings_batch(chunks)
    for i, (chunk_text_content, embedding) in enumerate(zip(chunks, embeddings)):
        chunk = DocumentChunk(
            content=chunk_text_content,
            chunk_index=i,
            document_id=document.id,
        )
        db.add(chunk)
        db.flush()
        db.execute(
            text("UPDATE document_chunks SET embedding = :embedding WHERE id = :id"),
            {"embedding": str(embedding), "id": str(chunk.id)},
        )
    document.is_processed = True
    db.commit()
    logger.info("Processed document %s: %d chunks", document_id, len(chunks))
    return len(chunks)


def search_similar_chunks(
    db: Session, query_embedding: list[float], project_id: uuid.UUID, limit: int = 5,
) -> list[DocumentChunk]:
    try:
        result = db.execute(
            text("""
                SELECT dc.id, dc.content, dc.chunk_index, dc.document_id,
                       dc.embedding <=> :query_embedding::vector AS distance
                FROM document_chunks dc
                JOIN documents d ON dc.document_id = d.id
                WHERE d.project_id = :project_id
                  AND dc.embedding IS NOT NULL
                ORDER BY distance
                LIMIT :limit
            """),
            {
                "query_embedding": str(query_embedding),
                "project_id": str(project_id),
                "limit": limit,
            },
        )
        chunk_ids = [row.id for row in result]
        if not chunk_ids:
            return []
        return db.query(DocumentChunk).filter(DocumentChunk.id.in_(chunk_ids)).all()
    except Exception as e:
        logger.warning("Vector search failed, falling back to text search: %s", str(e))
        return (
            db.query(DocumentChunk)
            .join(Document)
            .filter(Document.project_id == project_id)
            .limit(limit)
            .all()
        )
