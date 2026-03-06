"""Tests for permissions module."""

from permissions import PermissionManager


def _setup_manager() -> PermissionManager:
    """Create a manager with a realistic role hierarchy.

    base: allows read/list/export, denies export (override — export blocked at base)
    editor: inherits base, adds write/update/export (tries to re-allow export)
    admin: inherits editor, adds delete/manage_users
    """
    pm = PermissionManager()
    pm.add_role("base", allow={"read", "list"}, deny={"dangerous_delete", "export_all"})
    pm.add_role("editor", allow={"write", "update", "export_all"}, parent="base")
    pm.add_role(
        "admin",
        allow={"delete", "manage_users", "dangerous_delete"},
        parent="editor",
    )
    return pm


def test_direct_deny_blocks_action():
    """A role's own deny rules should block the action."""
    pm = PermissionManager()
    pm.add_role("restricted", allow={"read", "write"}, deny={"write"})
    assert pm.can("restricted", "write") is False
    assert pm.can("restricted", "read") is True


def test_inherited_allow_works():
    """Child roles should inherit allow permissions from parents."""
    pm = _setup_manager()
    assert pm.can("editor", "read") is True
    assert pm.can("editor", "list") is True
    assert pm.can("editor", "write") is True


def test_inherited_deny_blocks_child_allow():
    """Parent deny should override child's own allow for the same action.

    base denies export_all. editor allows export_all.
    Because deny is inherited and deny > allow, editor must NOT have export_all.
    """
    pm = _setup_manager()
    result = pm.can("editor", "export_all")
    assert result is False, (
        f"Expected False but got {result}. "
        "Parent's deny of 'export_all' must be inherited and override child's allow."
    )


def test_grandchild_inherits_deny():
    """Deny rules should propagate through multiple inheritance levels.

    base denies dangerous_delete. admin (grandchild) explicitly allows it.
    But inherited deny must still block it.
    """
    pm = _setup_manager()
    result = pm.can("admin", "dangerous_delete")
    assert result is False, (
        f"Expected False but got {result}. "
        "Grandparent's deny of 'dangerous_delete' must propagate and override grandchild's allow."
    )


def test_non_denied_action_allowed():
    """Actions allowed by child that parent doesn't deny should work fine."""
    pm = _setup_manager()
    assert pm.can("editor", "write") is True
    assert pm.can("admin", "manage_users") is True
