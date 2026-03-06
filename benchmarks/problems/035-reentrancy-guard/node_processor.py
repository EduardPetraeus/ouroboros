class Node:
    """A tree node with a name and children."""

    def __init__(self, name, children=None):
        self.name = name
        self.children = children if children is not None else []


class NodeProcessor:
    """Processes a tree of nodes, collecting all node names."""

    def __init__(self):
        self.result = []

    def process(self, node):
        """Recursively process a node and all its children.

        Appends each node's name to self.result in pre-order.
        """
        self.result.append(node.name)
        for child in node.children:
            self.process(child)
        return self.result

    def reset(self):
        """Clear the result list."""
        self.result = []
