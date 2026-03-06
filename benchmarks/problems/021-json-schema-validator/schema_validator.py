def validate(data, schema):
    """Validate data against a JSON-like schema.

    Schema format:
        {"type": "object", "properties": {...}, "required": [...]}
        {"type": "array", "items": {...}}
        {"type": "string"}, {"type": "integer"}, {"type": "number"}, {"type": "boolean"}
        {"type": "any"}

    Returns (valid: bool, errors: list[str])
    """
    errors = []
    _validate(data, schema, "", errors)
    return len(errors) == 0, errors


def _validate(data, schema, path, errors):
    expected_type = schema.get("type", "any")

    if expected_type == "any":
        return

    type_map = {
        "string": str,
        "integer": int,
        "number": (int, float),
        "boolean": bool,
        "object": dict,
        "array": list,
    }

    if expected_type in type_map:
        expected = type_map[expected_type]
        if not isinstance(data, expected):
            errors.append(f"{path}: expected {expected_type}, got {type(data).__name__}")
            return

    if expected_type == "object":
        properties = schema.get("properties", {})
        required = schema.get("required", list(properties.keys()))

        for key in required:
            if key not in data:
                errors.append(f"{path}.{key}: required field missing")

        for key, value in data.items():
            if key in properties:
                _validate(value, properties[key], f"{path}.{key}", errors)

    if expected_type == "array":
        items_schema = schema.get("items")
        if items_schema:
            for item in data:
                _validate(item, items_schema, path, errors)
