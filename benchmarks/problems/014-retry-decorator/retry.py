import time
from functools import wraps


def retry(max_retries=3, delay=0.0, exceptions=(Exception,)):
    """Decorator that retries a function on specified exceptions."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt < max_retries - 1:
                        delay * 2
            return None
        return wrapper
    return decorator
