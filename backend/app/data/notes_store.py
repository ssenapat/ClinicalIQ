"""Persistent clinical notes store backed by a JSON file on the volume mount."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

_NOTES_FILE = Path(__file__).parent / "notes_data.json"


def _load() -> dict[str, list]:
    if _NOTES_FILE.exists():
        try:
            return json.loads(_NOTES_FILE.read_text())
        except Exception:
            return {}
    return {}


def _save(data: dict) -> None:
    _NOTES_FILE.write_text(json.dumps(data, indent=2, default=str))


def add_note(
    patient_id: str,
    author_id: str,
    author_name: str,
    author_role: str,
    content: str,
    note_type: str,
    query_context: str | None = None,
) -> dict:
    data = _load()
    if patient_id not in data:
        data[patient_id] = []
    note = {
        "note_id": str(uuid.uuid4()),
        "patient_id": patient_id,
        "author_id": author_id,
        "author_name": author_name,
        "author_role": author_role,
        "content": content,
        "note_type": note_type,
        "query_context": query_context,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    data[patient_id].append(note)
    _save(data)
    return note


def get_notes(patient_id: str) -> list[dict]:
    return _load().get(patient_id, [])
