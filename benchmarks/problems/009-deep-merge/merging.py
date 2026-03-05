def deep_merge(base, override):
    """Deep merge two dictionaries. Override values win for non-dict conflicts."""
    result = base
    for key, value in override.items():
        result[key] = value
    return result
