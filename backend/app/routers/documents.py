from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional, List
from uuid import uuid4

from app.auth.deps import get_current_user_id
from app.services.embeddings import embed_texts
from app.vectorstore.chroma_client import get_user_collection

router = APIRouter(prefix="/documents", tags=["documents"])


class UploadTextBody(BaseModel):
    title: Optional[str] = None
    text: str
    chunk_size: int = 800
    chunk_overlap: int = 120


def chunk_text(text: str, chunk_size: int = 800, chunk_overlap: int = 120) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []

    # simple whitespace normalize
    text = " ".join(text.split())

    chunks = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end == n:
            break

        # overlap
        start = max(0, end - chunk_overlap)

    return chunks


@router.post("/upload")
def upload_text(body: UploadTextBody, user_id: str = Depends(get_current_user_id)):
    chunks = chunk_text(body.text, body.chunk_size, body.chunk_overlap)
    if not chunks:
        return {"doc_id": None, "chunks_added": 0, "message": "No text to index"}

    doc_id = str(uuid4())
    title = body.title or "untitled"

    # embed and store in user's chroma collection
    vectors = embed_texts(chunks)
    col = get_user_collection(user_id)

    ids = [f"{doc_id}:{i}" for i in range(len(chunks))]
    metadatas = [
        {"doc_id": doc_id, "title": title, "chunk_index": i}
        for i in range(len(chunks))
    ]

    col.add(
        ids=ids,
        embeddings=vectors,
        documents=chunks,
        metadatas=metadatas,
    )

    return {"doc_id": doc_id, "title": title, "chunks_added": len(chunks)}
