import re


def markdown_to_html(text):
    """Convert a subset of Markdown to HTML.

    Supports: headers (#), bold (**), italic (*), code blocks (```),
    inline code (`), paragraphs.
    """
    lines = text.split("\n")
    html_parts = []
    i = 0
    in_code_block = False

    while i < len(lines):
        line = lines[i]

        # Code blocks
        if line.startswith("```"):
            if in_code_block:
                html_parts.append("</code></pre>")
                in_code_block = False
            else:
                html_parts.append("<pre><code>")
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            html_parts.append(line)
            i += 1
            continue

        # Headers
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            content = line[level:].strip()
            html_parts.append(f"<h{level}>{content}</h{level}>")
            i += 1
            continue

        # Empty line
        if not line.strip():
            i += 1
            continue

        # Paragraph — collect consecutive non-empty lines
        para_lines = []
        while i < len(lines) and lines[i].strip() and not lines[i].startswith("#"):
            para_lines.append(lines[i])
            i += 1

        para_text = " ".join(para_lines)
        para_text = _inline_format(para_text)
        html_parts.append(f"<p>{para_text}</p>")

    return "\n".join(html_parts)


def _inline_format(text):
    """Apply inline formatting: bold, italic, inline code."""
    # Inline code (must be first to avoid processing inside code)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

    # Bold
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

    # Italic — but not inside bold
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)

    return text
