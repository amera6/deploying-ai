import os
import chromadb
from openai import OpenAI
from services.openai_client import get_openai_client

COLLECTION_NAME = "qualbuddy_corpus"
EMBED_MODEL = os.getenv("QUALBUDDY_EMBED_MODEL", "text-embedding-3-small")

def _embed(client: OpenAI, text: str) -> list[float]:
    return client.embeddings.create(model=EMBED_MODEL, input=[text]).data[0].embedding

def ask_rag(question: str, chroma_path: str, k: int = 6) -> dict:
    """
    Returns {context, citations}
    citations = list of {source, page?, type}
    """
    client = get_openai_client()
    chroma_client = chromadb.PersistentClient(path=chroma_path)
    col = chroma_client.get_collection(COLLECTION_NAME)

    q_emb = _embed(client, question)
    res = col.query(query_embeddings=[q_emb], n_results=k, include=["documents", "metadatas", "distances"])

    docs = res["documents"][0]
    metas = res["metadatas"][0]

    context = "\n\n---\n\n".join(docs)
    citations = []
    for m in metas:
        c = {"source": m.get("source"), "type": m.get("type")}
        if "page" in m:
            c["page"] = m["page"]
        citations.append(c)

    return {"context": context, "citations": citations}