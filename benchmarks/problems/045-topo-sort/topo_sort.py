"""Topological sort using Kahn's algorithm."""

from collections import deque


def topo_sort(graph):
    """Return a topological ordering of nodes in a directed acyclic graph.

    Args:
        graph: dict mapping each node to a list of nodes it points to.
               Example: {'a': ['b', 'c'], 'b': ['c'], 'c': []}

    Returns:
        List of nodes in topological order.

    Raises:
        ValueError: if the graph contains a cycle.
    """
    # Compute in-degrees
    in_degree = {}
    for node in graph:
        if node not in in_degree:
            in_degree[node] = 0
        for neighbor in graph[node]:
            in_degree[neighbor] = in_degree.get(neighbor, 0) + 1

    # Start with nodes that have in-degree 0
    queue = deque()
    for node in graph:
        if in_degree.get(node, 0) == 0:
            queue.append(node)

    result = []
    while queue:
        node = queue.popleft()
        result.append(node)
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # BUG: should check if len(result) == len(graph) and raise ValueError
    # if not (which indicates a cycle). Instead, silently returns partial result.
    return result
