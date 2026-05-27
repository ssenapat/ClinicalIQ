#!/usr/bin/env python3
"""Generate synthetic data and ingest into ChromaDB. Run once before starting the server."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.data.synthetic_generator import save_to_disk, get_all_documents
from app.data.ingestion import ingest_documents


def main():
    print("Step 1: Generating synthetic clinical documents...")
    save_to_disk()
    docs = get_all_documents()
    print(f"  Generated {len(docs)} documents across categories:")
    from collections import Counter
    cats = Counter(d["category"] for d in docs)
    for cat, count in sorted(cats.items()):
        print(f"    {cat}: {count} documents")

    print("\nStep 2: Ingesting documents into ChromaDB...")
    count = ingest_documents(reset=True)
    print(f"  ChromaDB collection now has {count} documents.")
    print("\nDone! Ready to start the server.")


if __name__ == "__main__":
    main()
