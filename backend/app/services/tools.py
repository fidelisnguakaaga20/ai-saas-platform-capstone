from __future__ import annotations
import re
from datetime import datetime
from typing import Any, Dict, List

from app.services.embeddings import embed_texts
from app.services.llm import generate_answer
from app.vectorstore.chroma_client import get_user_collection


# /// TOOL 1: time
def tool_time(_: Dict[str, Any]) -> Dict[str, Any]:
    return {"now": datetime.now().isoformat(timespec="seconds")}


# /// COMPAT ALIAS for simple_agent.py (prevents ImportError)
def tool_time_now() -> str:
    # /// returns a string timestamp (simple_agent expects a raw value)
    return datetime.now().isoformat(timespec="seconds")


# /// TOOL 2: calculator (safe, minimal)
_ALLOWED = re.compile(r"^[0-9\.\+\-\*\/\(\)\s]+$")


def tool_calc(payload: Dict[str, Any]) -> Dict[str, Any]:
    expr = (payload.get("expression") or "").strip()
    if not expr:
        return {"error": "expression required"}
    if not _ALLOWED.match(expr):
        return {"error": "invalid characters in expression"}
    try:
        # /// safe-ish eval: no names, no builtins
        result = eval(expr, {"__builtins__": {}}, {})
        return {"expression": expr, "result": result}
    except Exception as e:
        return {"error": f"calc failed: {e}"}


# /// COMPAT ALIAS for simple_agent.py (prevents ImportError)
def tool_calc_expression(expression: str):
    # /// returns the computed result or raises (simple_agent formats it)
    payload = {"expression": expression}
    out = tool_calc(payload)
    if "error" in out:
        # /// mimic a simple failure pattern
        raise ValueError(out["error"])
    return out["result"]


# /// TOOL 3: semantic search (user-scoped)
def tool_search(payload: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    query = (payload.get("query") or "").strip()
    top_k = int(payload.get("top_k") or 3)
    if not query:
        return {"error": "query required"}

    col = get_user_collection(user_id)
    qvec = embed_texts([query])[0]
    res = col.query(
        query_embeddings=[qvec],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    dists = res["distances"][0]

    results: List[Dict[str, Any]] = []
    for doc, meta, dist in zip(docs, metas, dists):
        results.append({"text": doc, "meta": meta, "distance": float(dist)})

    return {"results": results}


# /// TOOL 4: RAG lookup (user-scoped)
def tool_rag(payload: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    query = (payload.get("query") or "").strip()
    top_k = int(payload.get("top_k") or 3)
    if not query:
        return {"error": "query required"}

    col = get_user_collection(user_id)
    qvec = embed_texts([query])[0]
    res = col.query(
        query_embeddings=[qvec],
        n_results=top_k,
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
{query}

ANSWER:
"""

    answer = generate_answer(prompt)

    sources = [{"text": d, "meta": m} for d, m in zip(docs, metas)]
    return {"answer": answer, "sources": sources}
