from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.auth.deps import get_current_user_id
from app.services.embeddings import embed_texts
from app.vectorstore.chroma_client import get_user_collection

router = APIRouter(tags=["search"])

class SearchBody(BaseModel):
    query: str
    top_k: int = 5

@router.post("/search")
def search(body: SearchBody, user_id: str = Depends(get_current_user_id)):
    qvec = embed_texts([body.query])[0]
    col = get_user_collection(user_id)

    res = col.query(
        query_embeddings=[qvec],
        n_results=body.top_k,
        include=["documents", "metadatas", "distances"],
    )

    items = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        items.append({"text": doc, "meta": meta, "distance": dist})

    return {"results": items}
