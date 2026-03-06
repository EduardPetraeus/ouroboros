"""Role-based permission checker with inheritance."""

from __future__ import annotations


class PermissionManager:
    """Manages roles and their permissions with inheritance support.

    Each role has:
        - allow: set of permitted actions
        - deny: set of explicitly blocked actions (overrides allow)
        - parent: optional parent role to inherit from
    """

    def __init__(self):
        self._roles: dict[str, dict] = {}

    def add_role(
        self,
        name: str,
        allow: set[str] | None = None,
        deny: set[str] | None = None,
        parent: str | None = None,
    ) -> None:
        """Register a role with its permissions and optional parent."""
        if parent and parent not in self._roles:
            raise ValueError(f"Parent role '{parent}' does not exist")
        self._roles[name] = {
            "allow": allow or set(),
            "deny": deny or set(),
            "parent": parent,
        }

    def _resolve_permissions(self, role_name: str) -> tuple[set[str], set[str]]:
        """Resolve the full allow and deny sets for a role, including inherited."""
        role = self._roles[role_name]
        allow = set(role["allow"])
        deny = set(role["deny"])

        if role["parent"]:
            parent_allow, parent_deny = self._resolve_permissions(role["parent"])
            # Inherit allow from parent
            allow = parent_allow | allow
            # BUG: parent deny rules are NOT inherited
            # Should be: deny = parent_deny | deny

        return allow, deny

    def can(self, role_name: str, action: str) -> bool:
        """Check if a role is permitted to perform an action.

        Deny always takes precedence over allow.
        """
        if role_name not in self._roles:
            raise ValueError(f"Role '{role_name}' does not exist")

        allow, deny = self._resolve_permissions(role_name)

        if action in deny:
            return False
        return action in allow

    def get_effective_permissions(self, role_name: str) -> dict[str, set[str]]:
        """Return the resolved allow and deny sets for debugging."""
        allow, deny = self._resolve_permissions(role_name)
        return {"allow": allow - deny, "deny": deny}
