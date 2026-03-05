Examine the buggy code and trace through the logic:
- Follow the execution path that would trigger the reported bug
- Look for common bug patterns: off-by-one, wrong operator, missing edge case, incorrect formula
- Identify the exact line(s) that need to change

When the issue describes MULTIPLE bugs, enumerate each one explicitly:
  Bug 1: <what it is and where>
  Bug 2: <what it is and where>
  Bug 3: <what it is and where>

Then plan how to fix ALL of them together — some bugs may require coordinated
changes (e.g. restructuring a parser to fix both precedence and unary handling
at the same time). Do not fix bug 1 in isolation if the fix depends on bug 2.

Common multi-bug patterns to watch for:
- Parser without precedence levels → must add parse_term / parse_expr split
- Integer division used instead of float → change // to /
- Unary minus not handled → must check for leading '-' in parse_atom

RECURSIVE DESCENT PARSER — required 3-level structure:
  parse_expr  → handles + and -  (calls parse_term for each operand)
  parse_term  → handles * and /  (calls parse_atom for each operand)
  parse_atom  → handles numbers, unary minus, parenthesised sub-expressions

  Skeleton (all three bugs fixed together):

    def parse_expr(tokens, pos):
        left, pos = parse_term(tokens, pos)           # NOT parse_atom
        while pos < len(tokens) and tokens[pos] in "+-":
            op = tokens[pos]; pos += 1
            right, pos = parse_term(tokens, pos)      # NOT parse_atom
            left = left + right if op == "+" else left - right
        return left, pos

    def parse_term(tokens, pos):
        left, pos = parse_atom(tokens, pos)
        while pos < len(tokens) and tokens[pos] in "*/":
            op = tokens[pos]; pos += 1
            right, pos = parse_atom(tokens, pos)
            left = left * right if op == "*" else left / right   # float /
        return left, pos

    def parse_atom(tokens, pos):
        if tokens[pos] == "-":                        # unary minus
            val, pos = parse_atom(tokens, pos + 1)
            return -val, pos
        if tokens[pos] == "(":
            pos += 1
            result, pos = parse_expr(tokens, pos)
            return result, pos + 1                    # skip closing )
        return tokens[pos], pos + 1                   # numeric literal

Common line-by-line text processing patterns:
- Paragraph/block collectors: the while-loop condition must check ALL block-level
  markers as stop conditions — headers (startswith "#"), code fences (line starts
  with triple backticks), and blank lines. A missing stop condition causes the
  collector to absorb lines that belong to the next block entirely.

  Correct paragraph-collector guard (triple backtick shown as three backtick chars):

    FENCE = '`' * 3
    while (i < len(lines)
           and lines[i].strip()
           and not lines[i].startswith("#")
           and not lines[i].startswith(FENCE)):
        para_lines.append(lines[i])
        i += 1

  Without the FENCE check, a paragraph immediately before a code block will
  swallow the opening fence, all code lines, the closing fence, AND the line
  after the block — making it appear that "the code block eats the next line".

- Headers with trailing hashes: Markdown allows `## Heading ##` style.
  Always strip trailing '#' characters after stripping leading ones:

    level = len(line) - len(line.lstrip("#"))
    content = line[level:].strip().rstrip("#").strip()

INLINE FORMATTING — order is critical for Markdown converters:

  Process inline patterns in this fixed sequence to avoid regex interference:

  1. Inline code first — prevents asterisks inside backtick spans from matching:
       text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

  2. Bold-italic combined (MUST come before bold and italic separately).
     Triple asterisks: ***text*** → <strong><em>text</em></strong>
       text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)

  3. Bold (double asterisk):
       text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

  4. Italic — single asterisk only, NOT adjacent to another asterisk.
     Use lookahead/lookbehind to avoid matching the * inside **bold**:
       text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)

  Why the lookbehind/lookahead on italic matters:
  - Without it, \*(.+?)\* can match across ** markers and corrupt bold tags.
  - The negative assertions ensure only isolated single asterisks are matched.

  If bold-italic (***) is NOT handled before bold, the regex engine splits
  ***text*** as **[*text*]** leaving a stray asterisk that breaks italic.
