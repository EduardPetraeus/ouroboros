from config_cascade import load_config


def test_override_preserves_sibling_keys():
    """Overriding one key in a nested dict should keep other keys intact."""
    overrides = {"logging": {"level": "DEBUG"}}
    config = load_config(overrides)
    assert config["logging"]["level"] == "DEBUG"
    assert config["logging"]["format"] == "json"
    assert config["logging"]["output"] == "stdout"


def test_deep_nested_override():
    """Overriding a deeply nested value should preserve sibling keys at that level."""
    overrides = {"database": {"pool": {"max_size": 50}}}
    config = load_config(overrides)
    assert config["database"]["pool"]["max_size"] == 50
    assert config["database"]["pool"]["min_size"] == 2
    assert config["database"]["pool"]["timeout"] == 30
    assert config["database"]["host"] == "localhost"


def test_override_top_level_value():
    """Overriding a top-level non-dict value should just replace it."""
    overrides = {"app_name": "custom_app"}
    config = load_config(overrides)
    assert config["app_name"] == "custom_app"
    assert config["version"] == "1.0.0"


def test_no_overrides_returns_defaults():
    """Calling load_config with no overrides should return defaults unchanged."""
    config = load_config()
    assert config["app_name"] == "myapp"
    assert config["logging"]["level"] == "INFO"
    assert config["database"]["pool"]["max_size"] == 10


def test_multiple_nested_overrides():
    """Overriding keys across multiple nested sections simultaneously."""
    overrides = {
        "logging": {"level": "ERROR"},
        "features": {"rate_limiting": {"max_requests": 500}},
    }
    config = load_config(overrides)
    assert config["logging"]["level"] == "ERROR"
    assert config["logging"]["format"] == "json"
    assert config["features"]["rate_limiting"]["max_requests"] == 500
    assert config["features"]["rate_limiting"]["enabled"] is True
    assert config["features"]["caching"] is True
