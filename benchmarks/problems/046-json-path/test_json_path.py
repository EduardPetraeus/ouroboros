"""Tests for json_path module."""

from json_path import query


SAMPLE_DATA = {
    "user": {
        "name": "Alice",
        "scores": [95, 87, 92],
        "addresses": [
            {"city": "Oslo", "zip": "0150"},
            {"city": "Bergen", "zip": "5003"},
        ],
    },
    "tags": ["python", "data"],
    "metadata": {"flags": [True, False, True]},
}


def test_simple_dot_path():
    """Basic dot notation without array indices should work."""
    assert query(SAMPLE_DATA, "user.name") == "Alice"


def test_array_index_returns_correct_type_int():
    """Array index at end of path should return int, not string."""
    result = query(SAMPLE_DATA, "user.scores[1]")
    assert result == 87
    assert isinstance(result, int)


def test_array_index_returns_correct_type_bool():
    """Array index at end of path should return bool, not string."""
    result = query(SAMPLE_DATA, "metadata.flags[0]")
    assert result is True
    assert isinstance(result, bool)


def test_array_index_mid_path_then_dot():
    """Array index in the middle of a path should still resolve correctly."""
    result = query(SAMPLE_DATA, "user.addresses[0].city")
    assert result == "Oslo"


def test_array_index_returns_nested_dict():
    """Array index at end of path should return the dict object, not its string repr."""
    result = query(SAMPLE_DATA, "user.addresses[1]")
    assert isinstance(result, dict)
    assert result["city"] == "Bergen"
    assert result["zip"] == "5003"
