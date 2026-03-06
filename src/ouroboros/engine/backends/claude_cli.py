"""Claude CLI backend: uses `claude -p` for generation."""

import os
import shutil
import subprocess

from ouroboros.engine.backends.base import BaseBackend

CLAUDE_BIN = shutil.which("claude") or "/opt/homebrew/bin/claude"


class ClaudeCliBackend(BaseBackend):
    """Backend that calls claude CLI (`claude -p`)."""

    def generate(self, system_prompt: str, user_message: str) -> str:
        cmd = [
            CLAUDE_BIN,
            "-p",
            "--output-format",
            "text",
            "--system-prompt",
            system_prompt,
        ]

        if self.model:
            cmd.extend(["--model", self.model])

        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}

        result = subprocess.run(
            cmd,
            input=user_message,
            capture_output=True,
            text=True,
            timeout=self.timeout,
            env=env,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"claude -p failed (exit {result.returncode}): {result.stderr[:500]}"
            )

        return result.stdout
