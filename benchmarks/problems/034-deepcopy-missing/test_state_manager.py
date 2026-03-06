from state_manager import StateManager


def test_snapshot_not_affected_by_later_set():
    """Setting a new key after snapshot should not change the snapshot."""
    sm = StateManager()
    sm.set("x", 1)
    sm.save_snapshot("v1")
    sm.set("y", 2)
    snapshot = sm.get_snapshot("v1")
    assert "y" not in snapshot


def test_snapshot_preserves_original_value():
    """Overwriting a key after snapshot should not change snapshot's value."""
    sm = StateManager()
    sm.set("count", 10)
    sm.save_snapshot("before")
    sm.set("count", 99)
    snapshot = sm.get_snapshot("before")
    assert snapshot["count"] == 10


def test_nested_mutation_does_not_corrupt_snapshot():
    """Mutating a nested structure after snapshot should not affect it."""
    sm = StateManager()
    sm.set("items", [1, 2, 3])
    sm.save_snapshot("clean")
    sm.get("items").append(4)
    snapshot = sm.get_snapshot("clean")
    assert snapshot["items"] == [1, 2, 3]


def test_restore_gives_independent_copy():
    """Restoring a snapshot and modifying state should not corrupt snapshot."""
    sm = StateManager()
    sm.set("a", {"nested": True})
    sm.save_snapshot("safe")
    sm.restore_snapshot("safe")
    sm.state["a"]["nested"] = False
    second_snapshot = sm.get_snapshot("safe")
    assert second_snapshot["a"]["nested"] is True


def test_multiple_snapshots_independent():
    """Two snapshots taken at different times should be independent."""
    sm = StateManager()
    sm.set("val", 1)
    sm.save_snapshot("s1")
    sm.set("val", 2)
    sm.save_snapshot("s2")
    sm.set("val", 3)
    assert sm.get_snapshot("s1")["val"] == 1
    assert sm.get_snapshot("s2")["val"] == 2
