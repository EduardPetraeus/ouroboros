from merging import deep_merge


def test_simple_merge():
    assert deep_merge({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}


def test_override():
    assert deep_merge({"a": 1}, {"a": 2}) == {"a": 2}


def test_nested_merge():
    result = deep_merge({"a": {"x": 1}}, {"a": {"y": 2}})
    assert result == {"a": {"x": 1, "y": 2}}


def test_deep_nested():
    base = {"a": {"b": {"c": 1, "d": 2}}}
    override = {"a": {"b": {"d": 3, "e": 4}}}
    result = deep_merge(base, override)
    assert result == {"a": {"b": {"c": 1, "d": 3, "e": 4}}}


def test_no_mutation():
    base = {"a": 1, "b": 2}
    original_base = {"a": 1, "b": 2}
    deep_merge(base, {"c": 3})
    assert base == original_base


def test_empty():
    assert deep_merge({}, {"a": 1}) == {"a": 1}
    assert deep_merge({"a": 1}, {}) == {"a": 1}
