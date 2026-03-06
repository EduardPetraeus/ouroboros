"""Simple B-tree (order 3) with insert and search."""

MAX_KEYS = 2  # Order 3: max 2 keys per node


class BTreeNode:
    """A node in the B-tree."""

    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf


class BTree:
    """A B-tree of order 3 (each node holds at most 2 keys)."""

    def __init__(self):
        self.root = BTreeNode(leaf=True)

    def search(self, key, node=None):
        """Search for a key in the B-tree. Returns True if found."""
        if node is None:
            node = self.root

        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        if i < len(node.keys) and key == node.keys[i]:
            return True

        if node.leaf:
            return False

        return self.search(key, node.children[i])

    def insert(self, key):
        """Insert a key into the B-tree."""
        root = self.root
        if len(root.keys) == MAX_KEYS:
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
        self._insert_non_full(self.root, key)

    def _insert_non_full(self, node, key):
        """Insert key into a node that is guaranteed to be non-full."""
        i = len(node.keys) - 1

        if node.leaf:
            node.keys.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            if len(node.children[i].keys) == MAX_KEYS:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key)

    def _split_child(self, parent, index):
        """Split a full child node, promoting the middle key to parent."""
        child = parent.children[index]
        mid = MAX_KEYS // 2

        new_node = BTreeNode(leaf=child.leaf)
        promoted_key = child.keys[mid]

        new_node.keys = child.keys[mid + 1 :]
        child.keys = child.keys[:mid]

        if not child.leaf:
            new_node.children = child.children[mid + 1 :]
            child.children = child.children[: mid + 1]

        parent.children.insert(index + 1, new_node)

        # BUG: always appends promoted key to the END of parent.keys
        # instead of inserting at the correct position (index).
        # This breaks key ordering when splitting a non-rightmost child.
        parent.keys.append(promoted_key)

    def get_all_keys(self):
        """Return all keys in the tree via in-order traversal."""
        result = []
        self._in_order(self.root, result)
        return result

    def _in_order(self, node, result):
        """Collect keys via in-order traversal."""
        for i, key in enumerate(node.keys):
            if not node.leaf:
                self._in_order(node.children[i], result)
            result.append(key)
        if not node.leaf and node.children:
            self._in_order(node.children[len(node.keys)], result)
