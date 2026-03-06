"""Tests for the backend abstraction layer."""

import pytest

from ouroboros.engine.backends.base import BaseBackend
from ouroboros.engine.backends.registry import get_backend


def test_base_backend_is_abstract():
    with pytest.raises(TypeError):
        BaseBackend()


def test_registry_returns_claude_cli():
    backend = get_backend("claude-cli")
    assert isinstance(backend, BaseBackend)
    assert backend.timeout == 300


def test_registry_with_model_and_timeout():
    backend = get_backend("claude-cli", model="sonnet", timeout=120)
    assert backend.model == "sonnet"
    assert backend.timeout == 120


def test_registry_unknown_backend():
    with pytest.raises(ValueError, match="Unknown backend"):
        get_backend("nonexistent")


def test_openai_backend_requires_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        get_backend("openai")


def test_anthropic_backend_requires_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        get_backend("anthropic")


def test_claude_cli_builds_correct_command():
    backend = get_backend("claude-cli", model="haiku")
    assert backend.model == "haiku"


def test_all_backends_registered():
    with pytest.raises(ValueError) as exc_info:
        get_backend("nonexistent")
    error_msg = str(exc_info.value)
    assert "claude-cli" in error_msg
    assert "openai" in error_msg
    assert "anthropic" in error_msg
