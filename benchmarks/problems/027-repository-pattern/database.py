"""Simple in-memory database with basic CRUD operations."""

from __future__ import annotations


class InMemoryDatabase:
    """A minimal in-memory store keyed by auto-incrementing integer IDs."""

    def __init__(self):
        self._store: dict[int, dict] = {}
        self._next_id: int = 1

    def insert(self, record: dict) -> int:
        """Insert a record and return its assigned ID."""
        record_id = self._next_id
        self._next_id += 1
        self._store[record_id] = {**record, "id": record_id}
        return record_id

    def get(self, record_id: int) -> dict | None:
        """Get a record by ID, or None if not found."""
        return self._store.get(record_id)

    def get_all(self) -> list[dict]:
        """Return all records as a list."""
        return list(self._store.values())

    def delete(self, record_id: int) -> bool:
        """Delete a record by ID. Returns True if it existed."""
        if record_id in self._store:
            del self._store[record_id]
            return True
        return False

    def update(self, record_id: int, fields: dict) -> dict | None:
        """Update specific fields of a record. Returns updated record or None."""
        if record_id not in self._store:
            return None
        self._store[record_id].update(fields)
        self._store[record_id]["id"] = record_id  # Prevent overwriting ID
        return self._store[record_id]

    def find(self, predicate) -> list[dict]:
        """Return all records matching a predicate function."""
        return [r for r in self._store.values() if predicate(r)]

    def count(self) -> int:
        """Return the total number of records."""
        return len(self._store)
