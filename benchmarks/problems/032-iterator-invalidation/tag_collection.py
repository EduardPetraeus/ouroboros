class TagCollection:
    """A simple collection of string tags."""

    def __init__(self):
        self.tags = []

    def add(self, tag):
        """Add a tag to the collection."""
        if tag not in self.tags:
            self.tags.append(tag)

    def delete_by_prefix(self, prefix):
        """Remove all tags that start with the given prefix."""
        for tag in self.tags:
            if tag.startswith(prefix):
                self.tags.remove(tag)

    def count(self):
        """Return the number of tags."""
        return len(self.tags)

    def has(self, tag):
        """Check if a tag exists."""
        return tag in self.tags

    def all(self):
        """Return a sorted list of all tags."""
        return sorted(self.tags)
