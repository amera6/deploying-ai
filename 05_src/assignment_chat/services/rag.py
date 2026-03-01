# services/rag.py
import os
import chromadb
from services.openai_client import get_openai_client

COLLECTION_NAME = "qualbuddy_corpus"
EMBED_MODEL = os.getenv("QUALBUDDY_EMBED_MODEL", "text-embedding-3-small")

def _embed(client, text: str) -> list[float]:
    return client.embeddings.create(model=EMBED_MODEL, input=[text]).data[0].embedding

def _make_query_variants(question: str) -> list[str]:
    """
    Lightweight multi-query expansion without extra LLM calls.
    Works well for 'define / assumption / how to check' style studying.
    """
    q = question.strip()
    return [
        q,
        f"{q} equation definition",
        f"{q} assumptions",
        f"{q} how to test check diagnostics",
    ]

def ask_rag(question: str, chroma_path: str, k: int = 10, multi_query: bool = True) -> dict:
    client = get_openai_client()
    chroma_client = chromadb.PersistentClient(path=chroma_path)
    col = chroma_client.get_collection(COLLECTION_NAME)

    queries = _make_query_variants(question) if multi_query else [question]

    # Retrieve small top-k per query, then merge + dedupe + rerank by distance
    k_per = max(3, k // len(queries))
    merged = {}  # key -> best (text, meta, dist)

    for q in queries:
        q_emb = _embed(client, q)
        res = col.query(
            query_embeddings=[q_emb],
            n_results=k_per,
            include=["documents", "metadatas", "distances"],
        )
        docs = res["documents"][0]
        metas = res["metadatas"][0]
        dists = res["distances"][0]

        for text, meta, dist in zip(docs, metas, dists):
            # dedupe key: same source+page+text chunk
            key = (meta.get("source"), meta.get("page"), text[:120])
            prev = merged.get(key)
            if (prev is None) or (dist < prev["dist"]):
                merged[key] = {"text": text, "meta": meta, "dist": dist}

    # Sort by best (lowest) distance and keep top k
    ranked = sorted(merged.values(), key=lambda x: x["dist"])[:k]

    snippets = []
    for i, item in enumerate(ranked, start=1):
        meta = item["meta"]
        sid = f"S{i}"
        src = meta.get("source", "unknown")
        page = meta.get("page")
        label = f"{src}" + (f" p.{page}" if page else "")
        snippets.append({"id": sid, "label": label, "text": item["text"]})

    return {"snippets": snippets, "queries_used": queries}