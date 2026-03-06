"""Backend abstraction for LLM providers."""

from ouroboros.engine.backends.base import BaseBackend
from ouroboros.engine.backends.registry import get_backend

__all__ = ["BaseBackend", "get_backend"]
