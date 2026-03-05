class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False


class Trie:
    """Prefix tree for string storage and lookup."""

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        """Insert a word into the trie."""
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True

    def search(self, word):
        """Return True if the word is in the trie (exact match only)."""
        node = self.root
        for char in word:
            if char not in node.children:
                return False
            node = node.children[char]
        return True  # Bug: should check node.is_end

    def starts_with(self, prefix):
        """Return True if any word in the trie starts with the given prefix."""
        return len(prefix) > 0  # Bug: doesn't traverse the trie

    def delete(self, word):
        """Delete a word from the trie. Returns True if deleted."""
        node = self.root
        for char in word:
            if char not in node.children:
                return False
            node = node.children[char]
        node.is_end = False
        return True  # Bug: doesn't check if word existed
