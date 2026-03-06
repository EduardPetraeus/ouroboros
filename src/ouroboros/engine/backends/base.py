"""Abstract base class for LLM backends."""

from abc import ABC, abstractmethod


class BaseBackend(ABC):
    """Base class for all LLM backends.

    Each backend wraps a specific LLM provider (Claude CLI, OpenAI API, etc.)
    and exposes a single `generate` method.
    """

    def __init__(self, model: str | None = None, timeout: int = 300):
        self.model = model
        self.timeout = timeout

    @abstractmethod
    def generate(self, system_prompt: str, user_message: str) -> str:
        """Generate a response from the LLM.

        Args:
            system_prompt: System-level instructions for the model.
            user_message: The user's message/prompt.

        Returns:
            The model's text response.

        Raises:
            RuntimeError: If the generation fails.
        """
