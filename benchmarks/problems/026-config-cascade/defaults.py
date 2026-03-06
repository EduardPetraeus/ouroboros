"""Default configuration values for the application."""

DEFAULT_CONFIG = {
    "app_name": "myapp",
    "version": "1.0.0",
    "logging": {
        "level": "INFO",
        "format": "json",
        "output": "stdout",
    },
    "database": {
        "host": "localhost",
        "port": 5432,
        "pool": {
            "min_size": 2,
            "max_size": 10,
            "timeout": 30,
        },
    },
    "features": {
        "caching": True,
        "compression": False,
        "rate_limiting": {
            "enabled": True,
            "max_requests": 100,
            "window_seconds": 60,
        },
    },
}


def get_defaults() -> dict:
    """Return a deep copy of the default configuration."""
    import copy

    return copy.deepcopy(DEFAULT_CONFIG)
