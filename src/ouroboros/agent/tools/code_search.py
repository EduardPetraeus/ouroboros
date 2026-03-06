"""Code search utility for finding relevant code in a repository."""

import re


def search_functions(code: str, name_pattern: str) -> list[dict]:
    """Find function definitions matching a literal name in source code."""
    results = []
    escaped = re.escape(name_pattern)
    pattern = re.compile(rf"def\s+({escaped})\s*\(([^)]*)\).*?:", re.MULTILINE)

    for match in pattern.finditer(code):
        func_name = match.group(1)
        params = match.group(2)
        line_num = code[: match.start()].count("\n") + 1
        results.append(
            {
                "name": func_name,
                "params": params,
                "line": line_num,
            }
        )

    return results


def search_classes(code: str, name_pattern: str) -> list[dict]:
    """Find class definitions matching a literal name in source code."""
    results = []
    escaped = re.escape(name_pattern)
    pattern = re.compile(rf"class\s+({escaped})\s*[\(:]", re.MULTILINE)

    for match in pattern.finditer(code):
        class_name = match.group(1)
        line_num = code[: match.start()].count("\n") + 1
        results.append(
            {
                "name": class_name,
                "line": line_num,
            }
        )

    return results


def find_imports(code: str) -> list[str]:
    """Extract all import statements from source code."""
    imports = []
    for line in code.split("\n"):
        stripped = line.strip()
        if stripped.startswith("import ") or stripped.startswith("from "):
            imports.append(stripped)
    return imports
