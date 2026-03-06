from node_processor import Node, NodeProcessor


def test_self_referencing_node():
    """A node that is its own child should not cause infinite recursion."""
    a = Node("a")
    a.children.append(a)
    np = NodeProcessor()
    result = np.process(a)
    assert result == ["a"]


def test_circular_pair():
    """Two nodes referencing each other should not cause infinite recursion."""
    a = Node("a")
    b = Node("b")
    a.children.append(b)
    b.children.append(a)
    np = NodeProcessor()
    result = np.process(a)
    assert set(result) == {"a", "b"}
    assert len(result) == 2


def test_deep_cycle():
    """A cycle buried several levels deep should be detected."""
    a = Node("a")
    b = Node("b")
    c = Node("c")
    a.children.append(b)
    b.children.append(c)
    c.children.append(a)
    np = NodeProcessor()
    result = np.process(a)
    assert result == ["a", "b", "c"]


def test_normal_tree_still_works():
    """A normal tree without cycles should process correctly."""
    tree = Node(
        "root",
        [
            Node("left", [Node("ll"), Node("lr")]),
            Node("right"),
        ],
    )
    np = NodeProcessor()
    result = np.process(tree)
    assert result == ["root", "left", "ll", "lr", "right"]


def test_diamond_without_cycle():
    """A shared child (diamond shape) should be visited once per parent edge,
    but if using identity-based guard, shared non-cyclic nodes are visited once."""
    shared = Node("shared")
    a = Node("a", [shared])
    b = Node("b", [shared])
    root = Node("root", [a, b])
    np = NodeProcessor()
    result = np.process(root)
    # With reentrancy guard using identity (id), shared is seen as already
    # processing on second visit. Both behaviors are acceptable:
    # ["root", "a", "shared", "b", "shared"] or ["root", "a", "shared", "b"]
    assert result[0] == "root"
    assert "a" in result
    assert "b" in result
    assert "shared" in result
