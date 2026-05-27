"""Ingest synthetic clinical documents into ChromaDB with chunking and overlap."""
from app.data.synthetic_generator import get_all_documents
from app.vectorstore.chromadb_client import get_collection

# Chunk size and overlap tuned for retrieval quality:
#   - 800 chars ≈ 200 tokens: fits comfortably in embedding context windows
#   - 150-char overlap preserves sentence boundaries across chunk splits
_CHUNK_SIZE = 800
_CHUNK_OVERLAP = 150


def _chunk_text(text: str, chunk_size: int = _CHUNK_SIZE, overlap: int = _CHUNK_OVERLAP) -> list[str]:
    """Splits text into overlapping chunks for better retrieval recall."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def _validate_doc(doc: dict) -> bool:
    """Rejects empty or clearly malformed documents before ingestion."""
    content = (doc.get("content") or "").strip()
    if len(content) < 20:
        print(f"  SKIPPED (too short): {doc.get('id', 'unknown')}")
        return False
    if not doc.get("patient_id"):
        print(f"  SKIPPED (no patient_id): {doc.get('id', 'unknown')}")
        return False
    return True


def ingest_documents(reset: bool = False) -> int:
    collection = get_collection()

    if reset:
        existing = collection.count()
        if existing > 0:
            all_ids = collection.get(include=[])["ids"]
            collection.delete(ids=all_ids)
            print(f"Deleted {existing} existing documents.")

    docs = get_all_documents()
    valid_docs = [d for d in docs if _validate_doc(d)]

    # Expand each document into chunks — chunk IDs are doc_id + chunk index
    chunk_records: list[dict] = []
    for doc in valid_docs:
        chunks = _chunk_text(doc["content"])
        for idx, chunk in enumerate(chunks):
            chunk_records.append({
                "id": f"{doc['id']}_chunk{idx}",
                "content": chunk,
                "metadata": {
                    "category": doc["category"],
                    "subcategory": doc.get("subcategory", ""),
                    "patient_id": doc.get("patient_id", ""),
                    "patient_name": doc.get("patient_name", ""),
                    "date": doc.get("date", ""),
                    "title": doc.get("title", ""),
                    "chunk_index": idx,
                    "source_doc_id": doc["id"],
                },
            })

    all_chunk_ids = [c["id"] for c in chunk_records]

    try:
        existing_result = collection.get(ids=all_chunk_ids, include=[])
        existing_ids = set(existing_result["ids"])
    except Exception:
        existing_ids = set()

    missing = [c for c in chunk_records if c["id"] not in existing_ids]

    if not missing:
        count = collection.count()
        print(f"All {count} chunks already ingested. Nothing to do.")
        return count

    print(f"Ingesting {len(missing)} new chunks (skipping {len(existing_ids)} existing)...")

    batch_size = 10
    for i in range(0, len(missing), batch_size):
        batch = missing[i:i + batch_size]
        collection.upsert(
            ids=[c["id"] for c in batch],
            documents=[c["content"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
        )

    final_count = collection.count()
    print(f"Collection now has {final_count} chunks.")
    return final_count


if __name__ == "__main__":
    ingest_documents()
