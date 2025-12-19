from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth.deps import get_current_user_id
from app.services.embeddings import embed_texts
from app.services.llm import generate_answer
from app.vectorstore.chroma_client import get_user_collection

router = APIRouter(prefix="/rag", tags=["rag"])

class RagChatBody(BaseModel):
    query: str
    top_k: int = 3

@router.post("/chat")
def rag_chat(body: RagChatBody, user_id: str = Depends(get_current_user_id)):
    col = get_user_collection(user_id)

    qvec = embed_texts([body.query])[0]
    res = col.query(
        query_embeddings=[qvec],
        n_results=body.top_k,
        include=["documents", "metadatas", "distances"],
    )

    docs = res["documents"][0]
    metas = res["metadatas"][0]

    context_blocks = []
    for i, (doc, meta) in enumerate(zip(docs, metas), start=1):
        title = meta.get("title", "untitled")
        idx = meta.get("chunk_index", 0)
        context_blocks.append(f"[{i}] ({title} / chunk {idx}) {doc}")

    context = "\n\n".join(context_blocks)

    prompt = f"""You are a helpful assistant.
Answer the user's question using ONLY the context below.
If the context is insufficient, say: "I don't know based on the provided documents."

CONTEXT:
{context}

QUESTION:
{body.query}

ANSWER:
"""

    answer = generate_answer(prompt)

    sources = [
        {"text": d, "meta": m}
        for d, m in zip(docs, metas)
    ]

    return {"answer": answer, "sources": sources}
