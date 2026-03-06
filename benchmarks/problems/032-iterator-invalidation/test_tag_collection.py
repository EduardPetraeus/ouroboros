from tag_collection import TagCollection


def test_delete_consecutive_matches():
    """Consecutive tags with the same prefix should all be removed."""
    tc = TagCollection()
    tc.add("env:dev")
    tc.add("env:staging")
    tc.add("env:prod")
    tc.delete_by_prefix("env:")
    assert tc.count() == 0


def test_delete_preserves_non_matching():
    """Tags not matching the prefix should be preserved."""
    tc = TagCollection()
    tc.add("env:dev")
    tc.add("team:backend")
    tc.add("env:prod")
    tc.add("team:frontend")
    tc.delete_by_prefix("env:")
    assert tc.all() == ["team:backend", "team:frontend"]


def test_delete_all_same_prefix():
    """Deleting when all tags share the prefix should empty the collection."""
    tc = TagCollection()
    for i in range(5):
        tc.add(f"tmp:{i}")
    tc.delete_by_prefix("tmp:")
    assert tc.count() == 0


def test_delete_no_match():
    """Deleting a prefix with no matches should leave the collection unchanged."""
    tc = TagCollection()
    tc.add("app:web")
    tc.add("app:api")
    tc.delete_by_prefix("env:")
    assert tc.count() == 2


def test_delete_alternating_matches():
    """Alternating matching and non-matching tags should work correctly."""
    tc = TagCollection()
    tc.add("x:1")
    tc.add("y:1")
    tc.add("x:2")
    tc.add("y:2")
    tc.add("x:3")
    tc.delete_by_prefix("x:")
    assert tc.all() == ["y:1", "y:2"]
