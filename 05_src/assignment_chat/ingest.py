import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
import chromadb
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openai import OpenAI
from services.openai_client import get_openai_client


# Load course secrets (adjust path if your .secrets is elsewhere)
load_dotenv(Path(__file__).resolve().parents[1] / ".secrets")
load_dotenv(Path(__file__).resolve().parents[1] / ".env")  # optional


CORPUS_DIR = Path(__file__).parent / "data" / "corpus"
CHROMA_DIR = Path(__file__).parent / "chroma"
COLLECTION_NAME = "qualbuddy_corpus"

EMBED_MODEL = os.getenv("QUALBUDDY_EMBED_MODEL", "text-embedding-3-small")

def read_pdf(path: Path) -> list[dict]:
    reader = PdfReader(str(path))
    out = []
    for i, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if text:
            out.append({"text": text, "meta": {"source": path.name, "page": i + 1, "type": "pdf"}})
    return out

def read_md(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    return [{"text": text, "meta": {"source": path.name, "type": "md"}}]

def embed_texts(client: OpenAI, texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]

def main():
    assert CORPUS_DIR.exists(), f"Missing corpus dir: {CORPUS_DIR}"

    client = get_openai_client()

    # Load raw docs
    docs = []
    for p in CORPUS_DIR.glob("*.pdf"):
        docs.extend(read_pdf(p))
    for p in CORPUS_DIR.glob("*.md"):
        docs.extend(read_md(p))

    # Chunk
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    chunks, metas, ids = [], [], []
    for d in docs:
        for c in splitter.split_text(d["text"]):
            chunks.append(c)
            metas.append(d["meta"])
            ids.append(str(uuid.uuid4()))

    # Embed in batches
    batch_size = 96
    embeddings = []
    for i in range(0, len(chunks), batch_size):
        embeddings.extend(embed_texts(client, chunks[i:i+batch_size]))

    # Persist to Chroma
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        chroma_client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    col = chroma_client.create_collection(name=COLLECTION_NAME)

    col.add(ids=ids, documents=chunks, metadatas=metas, embeddings=embeddings)

    print(f"✅ Indexed {len(chunks)} chunks from {len(list(CORPUS_DIR.glob('*')))} files into {CHROMA_DIR}")

if __name__ == "__main__":
    main()