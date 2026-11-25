from __future__ import annotations
from pathlib import Path
import chromadb
from app.config import get_settings

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_client = None
_collection = None


def _get_embedding_function():
    s = get_settings()
    if s.openai_api_key:
        from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
        return OpenAIEmbeddingFunction(
            api_key=s.openai_api_key,
            model_name="text-embedding-3-small",
        )
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
    return DefaultEmbeddingFunction()


def get_client() -> chromadb.ClientAPI:
    """Local on-disk Chroma (SQLite + HNSW files under chroma_persist_dir)."""
    global _client
    if _client is None:
        s = get_settings()
        path = Path(s.chroma_persist_dir)
        if not path.is_absolute():
            path = _BACKEND_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(path))
    return _client


def get_collection():
    global _collection
    if _collection is None:
        s = get_settings()
        _collection = get_client().get_or_create_collection(
            name=s.chroma_collection_name,
            embedding_function=_get_embedding_function(),
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def semantic_search(
    query: str,
    n_results: int = 5,
    where: dict | None = None,
) -> list[dict]:
    collection = get_collection()
    kwargs: dict = {
        "query_texts": [query],
        "n_results": n_results,
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        kwargs["where"] = where

    results = collection.query(**kwargs)

    docs = []
    if results["documents"] and results["documents"][0]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            docs.append({"content": doc, "metadata": meta, "score": 1 - dist})
    return docs


def search_by_category(
    query: str,
    category: str,
    n_results: int = 3,
    patient_id: str | None = None,
) -> list[dict]:
    """Semantic search filtered by category, optionally also by patient_id."""
    if patient_id:
        where = {
            "$and": [
                {"category": {"$eq": category}},
                {"patient_id": {"$eq": patient_id}},
            ]
        }
    else:
        where = {"category": category}
    return semantic_search(query, n_results=n_results, where=where)
