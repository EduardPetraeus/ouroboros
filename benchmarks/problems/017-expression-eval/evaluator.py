def evaluate(expression):
    """Evaluate an arithmetic expression string with +, -, *, / and parentheses."""
    tokens = tokenize(expression)
    result, _ = parse_expr(tokens, 0)
    return result


def tokenize(expression):
    """Split expression into tokens (numbers and operators)."""
    tokens = []
    i = 0
    s = expression.replace(" ", "")
    while i < len(s):
        if s[i].isdigit() or s[i] == ".":
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            tokens.append(float(s[i:j]))
            i = j
        elif s[i] in "+-*/()":
            tokens.append(s[i])
            i += 1
        else:
            raise ValueError(f"Unexpected character: {s[i]}")
    return tokens


def parse_expr(tokens, pos):
    """Parse and evaluate expression left-to-right (no precedence)."""
    left, pos = parse_atom(tokens, pos)

    while pos < len(tokens) and tokens[pos] in "+-*/":
        op = tokens[pos]
        pos += 1
        right, pos = parse_atom(tokens, pos)
        if op == "+":
            left = left + right
        elif op == "-":
            left = left - right
        elif op == "*":
            left = left * right
        elif op == "/":
            left = left // right

    return left, pos


def parse_atom(tokens, pos):
    """Parse a number or parenthesized expression."""
    if tokens[pos] == "(":
        pos += 1  # skip (
        result, pos = parse_expr(tokens, pos)
        pos += 1  # skip )
        return result, pos
    else:
        return tokens[pos], pos + 1
