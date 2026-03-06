"""Tests for etl_pipeline module."""

from etl_pipeline import extract, transform, run_pipeline


def test_extract_creates_dicts():
    """Extract should convert raw rows to dicts with correct headers."""
    rows = [["Alice", 30], ["Bob", 25]]
    result = extract(rows, ["name", "age"])
    assert result == [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]


def test_transform_keeps_partial_records():
    """Records with some None fields are valid and MUST be kept."""
    records = [
        {"name": "Alice", "email": "alice@example.com", "phone": None},
        {"name": "Bob", "email": None, "phone": "555-1234"},
    ]
    result = transform(records)
    assert len(result) == 2, (
        f"Expected 2 records (partial records are valid), got {len(result)}. "
        "Transform should only drop records where ALL fields are None."
    )
    assert result[0]["name"] == "Alice"
    assert result[1]["name"] == "Bob"


def test_transform_drops_fully_empty_records():
    """Records where ALL fields are None should be dropped."""
    records = [
        {"name": "Alice", "email": "a@b.com", "phone": None},
        {"name": None, "email": None, "phone": None},  # fully empty — drop
    ]
    result = transform(records)
    assert len(result) == 1
    assert result[0]["name"] == "Alice"


def test_transform_strips_whitespace():
    """String values should be stripped; empty strings become None."""
    records = [{"name": "  Alice  ", "note": "  ", "age": 30}]
    result = transform(records)
    assert len(result) == 1
    assert result[0]["name"] == "Alice"
    assert result[0]["note"] is None  # empty string -> None
    assert result[0]["age"] == 30


def test_full_pipeline_preserves_partial():
    """End-to-end: partial rows from raw data must survive the pipeline."""
    headers = ["id", "name", "email"]
    raw_rows = [
        [1, "Alice", "alice@test.com"],
        [2, "Bob", None],  # partial — valid
        [3, None, None],  # partial — valid (has id)
        [None, None, None],  # fully empty — drop
    ]
    result = run_pipeline(raw_rows, headers)
    assert result["total_loaded"] == 3, (
        f"Expected 3 loaded records but got {result['total_loaded']}. "
        "Only fully-None records should be dropped, not partial ones."
    )
