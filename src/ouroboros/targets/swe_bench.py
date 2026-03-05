"""SWE-bench adapter: loads problems from SWE-bench Lite dataset.

Requires Docker for evaluation. Not implemented in session 1.
"""


def load_problems() -> list[dict]:
    """Load SWE-bench Lite problems."""
    raise NotImplementedError(
        "SWE-bench adapter requires Docker. "
        "Use --target mini for Docker-free evaluation."
    )
