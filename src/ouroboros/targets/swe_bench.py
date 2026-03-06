"""SWE-bench adapter: loads problems from SWE-bench Lite dataset.

Provides both mock loading (for testing) and real dataset loading
(requires the `datasets` package from HuggingFace).
"""


def _estimate_difficulty(instance: dict) -> str:
    """Estimate problem difficulty based on heuristics."""
    patch = instance.get("patch", "")
    lines_changed = patch.count("\n")

    if lines_changed <= 10:
        return "easy"
    elif lines_changed <= 50:
        return "medium"
    else:
        return "hard"


def load_problems(max_problems: int | None = None) -> list[dict]:
    """Load SWE-bench Lite problems.

    Requires the `datasets` package. Downloads the dataset on first use.
    """
    try:
        from datasets import load_dataset
    except ImportError:
        raise RuntimeError(
            "datasets package required for SWE-bench. "
            "Install with: pip install ouroboros-agent[swe-bench] "
            "or use --target mini for Docker-free evaluation."
        )

    dataset = load_dataset("princeton-nlp/SWE-bench_Lite", split="test")

    problems = []
    for instance in dataset:
        problem = {
            "id": instance["instance_id"],
            "title": f"Fix {instance['repo']}#{instance['instance_id'].split('-')[-1]}",
            "description": instance.get("problem_statement", ""),
            "module": instance["instance_id"].replace("-", "_").replace(".", "_"),
            "repo": instance["repo"],
            "base_commit": instance.get("base_commit", ""),
            "patch": instance.get("patch", ""),
            "test_patch": instance.get("test_patch", ""),
            "difficulty": _estimate_difficulty(instance),
            "code": "",
            "test_code": "",
        }
        problems.append(problem)

    if max_problems:
        problems = problems[:max_problems]

    return problems


def load_problems_mock() -> list[dict]:
    """Load mock SWE-bench problems for testing without the dataset."""
    return [
        {
            "id": "swe-mock-001",
            "title": "Fix off-by-one in range calculation",
            "description": "The range function excludes the last element incorrectly.",
            "module": "swe_mock_range",
            "repo": "mock/repo",
            "base_commit": "abc123",
            "patch": "",
            "test_patch": "",
            "difficulty": "easy",
            "code": "def custom_range(start, end):\n    return list(range(start, end - 1))\n",
            "test_code": (
                "from swe_mock_range import custom_range\n\n"
                "def test_range():\n"
                "    assert custom_range(1, 5) == [1, 2, 3, 4]\n"
            ),
        },
    ]
