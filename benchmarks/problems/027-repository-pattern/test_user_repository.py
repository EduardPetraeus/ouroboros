import pytest

from user_repository import UserRepository


@pytest.fixture
def repo():
    """Create a repository pre-loaded with test users."""
    r = UserRepository()
    r.create_user("Alice", "alice@example.com", role="admin")
    r.create_user("Bob", "bob@example.com", role="user")
    r.create_user("Charlie", "charlie@example.com", role="user")
    return r


def test_empty_criteria_raises(repo):
    """Empty criteria dict should raise ValueError, not return all users."""
    with pytest.raises(ValueError, match="empty"):
        repo.find_by_criteria({})


def test_find_by_role(repo):
    """Should find users matching a specific role."""
    users = repo.find_by_criteria({"role": "user"})
    assert len(users) == 2
    names = {u["name"] for u in users}
    assert names == {"Bob", "Charlie"}


def test_find_by_multiple_criteria(repo):
    """Should match all criteria simultaneously."""
    users = repo.find_by_criteria({"role": "admin", "name": "Alice"})
    assert len(users) == 1
    assert users[0]["email"] == "alice@example.com"


def test_find_no_match(repo):
    """Should return empty list when no users match."""
    users = repo.find_by_criteria({"role": "superadmin"})
    assert users == []


def test_invalid_field_raises(repo):
    """Should raise KeyError for invalid field names in criteria."""
    with pytest.raises(KeyError):
        repo.find_by_criteria({"nonexistent_field": "value"})
