"""Anthropic API backend."""

import os

from ouroboros.engine.backends.base import BaseBackend


class AnthropicBackend(BaseBackend):
    """Backend that uses the Anthropic messages API."""

    def __init__(self, model: str | None = None, timeout: int = 300):
        super().__init__(model or "claude-sonnet-4-20250514", timeout)
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")

    def generate(self, system_prompt: str, user_message: str) -> str:
        try:
            import anthropic
        except ImportError:
            raise RuntimeError(
                "anthropic package required. Install with: pip install ouroboros-agent[anthropic]"
            )

        client = anthropic.Anthropic(api_key=self.api_key)

        response = client.messages.create(
            model=self.model,
            max_tokens=8192,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        text_blocks = [b.text for b in response.content if b.type == "text"]
        if not text_blocks:
            raise RuntimeError("Anthropic returned empty response")

        return "\n".join(text_blocks)
