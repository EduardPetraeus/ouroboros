"""Backend registry: factory function to get backend by name."""

from ouroboros.engine.backends.base import BaseBackend


_BACKEND_REGISTRY = {
    "claude-cli": "ouroboros.engine.backends.claude_cli.ClaudeCliBackend",
    "openai": "ouroboros.engine.backends.openai_api.OpenAIBackend",
    "anthropic": "ouroboros.engine.backends.anthropic_api.AnthropicBackend",
}


def get_backend(
    name: str = "claude-cli", model: str | None = None, timeout: int = 300
) -> BaseBackend:
    """Get a backend instance by name.

    Args:
        name: Backend name (claude-cli, openai, anthropic).
        model: Model name override (backend-specific).
        timeout: Timeout in seconds.

    Returns:
        A configured BaseBackend instance.

    Raises:
        ValueError: If the backend name is unknown.
    """
    if name not in _BACKEND_REGISTRY:
        available = ", ".join(sorted(_BACKEND_REGISTRY))
        raise ValueError(f"Unknown backend: {name!r}. Available: {available}")

    # Lazy import to avoid requiring all provider packages
    import importlib

    module_path, class_name = _BACKEND_REGISTRY[name].rsplit(".", 1)
    module = importlib.import_module(module_path)
    backend_class = getattr(module, class_name)

    return backend_class(model=model, timeout=timeout)
