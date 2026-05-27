from __future__ import annotations
import chromadb
from app.config import get_settings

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


def get_client() -> chromadb.CloudClient:
    global _client
    if _client is None:
        s = get_settings()
        _client = chromadb.CloudClient(
            api_key=s.chroma_api_key,
            tenant=s.chroma_tenant,
            database=s.chroma_database,
        )
    return _client


def get_collection():
    global _collection
    if _collection is None:
        client = get_client()
        s = get_settings()
        ef = _get_embedding_function()
        try:
            _collection = client.get_or_create_collection(
                name=s.chroma_collection_name,
                embedding_function=ef,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception:
            try:
                client.delete_collection(s.chroma_collection_name)
            except Exception:
                pass
            _collection = client.create_collection(
                name=s.chroma_collection_name,
                embedding_function=ef,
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
