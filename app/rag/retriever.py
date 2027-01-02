import hashlib
import re
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings

ROOT = Path(__file__).resolve().parents[2]
POLICY_DIR = ROOT / "knowledge_base" / "policies"


def load_policy_chunks(directory: Path = POLICY_DIR, chunk_words: int = 100, overlap: int = 20) -> list[dict[str, Any]]:
    chunks = []
    for path in sorted(directory.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        words = text.split()
        step = max(1, chunk_words - overlap)
        for start in range(0, len(words), step):
            body = " ".join(words[start:start + chunk_words]).strip()
            if body:
                chunks.append({"id": f"{path.stem}-{start}", "text": body, "source": path.name, "chunk": start // step})
    return chunks


class PolicyRetriever:
    """ChromaDB + SentenceTransformer when available; deterministic TF-IDF fallback offline."""
    def __init__(self, directory: Path = POLICY_DIR, top_k: int = 3):
        self.directory = directory
        self.top_k = top_k
        self.chunks = load_policy_chunks(directory)
        self._encoder = None
        self._collection = None
        self.mode = "tfidf-offline"
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self._matrix = self._vectorizer.fit_transform([item["text"] for item in self.chunks]) if self.chunks else None
        self._initialize_vector_store()

    def _initialize_vector_store(self) -> None:
        settings = get_settings()
        if not settings.enable_sentence_transformers or not self.chunks:
            return
        try:
            from sentence_transformers import SentenceTransformer
            import chromadb
            self._encoder = SentenceTransformer(settings.embedding_model)
            client = chromadb.PersistentClient(path=str(settings.vector_path))
            self._collection = client.get_or_create_collection(name="store_policy_chunks", metadata={"hnsw:space": "cosine"})
            existing = self._collection.get(include=["documents"])
            expected_documents = {chunk["id"]: chunk["text"] for chunk in self.chunks}
            stored_documents = dict(zip(existing.get("ids", []), existing.get("documents", [])))
            if stored_documents != expected_documents:
                if existing.get("ids"):
                    self._collection.delete(ids=existing["ids"])
                vectors = self._encoder.encode([chunk["text"] for chunk in self.chunks], normalize_embeddings=True).tolist()
                self._collection.add(ids=[c["id"] for c in self.chunks], documents=[c["text"] for c in self.chunks], metadatas=[{"source": c["source"], "chunk": c["chunk"]} for c in self.chunks], embeddings=vectors)
            self.mode = "sentence-transformers+chroma"
        except Exception:
            # Keep offline app usable; actual mode is returned with response metadata.
            self._encoder = None
            self._collection = None

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        k = min(top_k or self.top_k, len(self.chunks))
        if not query.strip() or k == 0:
            return []
        if self._collection is not None and self._encoder is not None:
            vector = self._encoder.encode([query], normalize_embeddings=True).tolist()
            result = self._collection.query(query_embeddings=vector, n_results=k, include=["documents", "metadatas", "distances"])
            return [{"text": text, "source": meta["source"], "chunk": meta["chunk"], "score": round(1 - distance, 4)} for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0])]
        scores = cosine_similarity(self._vectorizer.transform([query]), self._matrix)[0]
        indices = np.argsort(scores)[::-1][:k]
        return [{**self.chunks[int(i)], "score": round(float(scores[i]), 4)} for i in indices if scores[i] > 0]


def ingest_policies() -> dict[str, Any]:
    retriever = PolicyRetriever()
    return {"documents": len(list(POLICY_DIR.glob("*.md"))), "chunks": len(retriever.chunks), "vector_mode": retriever.mode}
