"""OpenAI API backend."""

import os

from ouroboros.engine.backends.base import BaseBackend


class OpenAIBackend(BaseBackend):
    """Backend that uses the OpenAI chat completions API."""

    def __init__(self, model: str | None = None, timeout: int = 300):
        super().__init__(model or "gpt-4o", timeout)
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

    def generate(self, system_prompt: str, user_message: str) -> str:
        try:
            import openai
        except ImportError:
            raise RuntimeError(
                "openai package required. Install with: pip install ouroboros-agent[openai]"
            )

        client = openai.OpenAI(api_key=self.api_key)

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            timeout=self.timeout,
        )

        content = response.choices[0].message.content
        if content is None:
            raise RuntimeError("OpenAI returned empty response")

        return content
