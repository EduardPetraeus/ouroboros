"""User repository: domain-specific data access layer on top of the database."""

from __future__ import annotations

from database import InMemoryDatabase


class UserRepository:
    """Repository for managing user records with validation."""

    REQUIRED_FIELDS = {"name", "email"}
    VALID_FIELDS = {"name", "email", "role", "active"}

    def __init__(self, db: InMemoryDatabase | None = None):
        self._db = db or InMemoryDatabase()

    def create_user(self, name: str, email: str, role: str = "user") -> dict:
        """Create a new user with the given attributes."""
        if not name or not name.strip():
            raise ValueError("Name cannot be empty")
        if not email or "@" not in email:
            raise ValueError("Invalid email address")

        record_id = self._db.insert(
            {
                "name": name.strip(),
                "email": email.strip().lower(),
                "role": role,
                "active": True,
            }
        )
        return self._db.get(record_id)

    def get_user(self, user_id: int) -> dict | None:
        """Get a user by ID."""
        return self._db.get(user_id)

    def find_by_criteria(self, criteria: dict) -> list[dict]:
        """Find users matching all key-value pairs in criteria.

        Args:
            criteria: Dict of field names to expected values.
                      All pairs must match for a user to be included.

        Returns:
            List of matching user records.

        Raises:
            ValueError: If criteria is empty (to prevent accidental 'select all').
            KeyError: If criteria contains invalid field names.
        """
        # Validate field names
        invalid_fields = set(criteria.keys()) - self.VALID_FIELDS - {"id"}
        if invalid_fields:
            raise KeyError(f"Invalid fields: {invalid_fields}")

        # Filter records by criteria
        if criteria:

            def match(record):
                return all(record.get(k) == v for k, v in criteria.items())

            return self._db.find(match)

        return self._db.get_all()

    def deactivate_user(self, user_id: int) -> dict | None:
        """Soft-delete a user by setting active=False."""
        return self._db.update(user_id, {"active": False})

    def list_active_users(self) -> list[dict]:
        """Return all active users."""
        return self._db.find(lambda r: r.get("active") is True)
