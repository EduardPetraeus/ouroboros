from schema_validator import validate


def test_simple_string():
    valid, errors = validate("hello", {"type": "string"})
    assert valid


def test_wrong_type():
    valid, errors = validate(42, {"type": "string"})
    assert not valid


def test_object_valid():
    schema = {
        "type": "object",
        "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
        "required": ["name"],
    }
    valid, errors = validate({"name": "Alice", "age": 30}, schema)
    assert valid


def test_object_missing_required():
    schema = {
        "type": "object",
        "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
        "required": ["name"],
    }
    valid, errors = validate({"age": 30}, schema)
    assert not valid


def test_object_optional_missing_ok():
    schema = {
        "type": "object",
        "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
        "required": ["name"],
    }
    valid, errors = validate({"name": "Alice"}, schema)
    assert valid


def test_nested_object():
    schema = {
        "type": "object",
        "properties": {
            "address": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            }
        },
        "required": ["address"],
    }
    valid, errors = validate({"address": {"city": 123}}, schema)
    assert not valid


def test_array_items():
    schema = {"type": "array", "items": {"type": "integer"}}
    valid, errors = validate([1, 2, "three"], schema)
    assert not valid


def test_array_valid():
    schema = {"type": "array", "items": {"type": "integer"}}
    valid, errors = validate([1, 2, 3], schema)
    assert valid


def test_boolean_not_integer():
    valid, errors = validate(True, {"type": "integer"})
    assert not valid
