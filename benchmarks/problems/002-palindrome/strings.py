def is_palindrome(text):
    """Check if a string is a palindrome (case-insensitive)."""
    text = text.lower().strip()
    for i in range(len(text) // 2):
        if text[i] != text[len(text) - i]:
            return False
    return True
