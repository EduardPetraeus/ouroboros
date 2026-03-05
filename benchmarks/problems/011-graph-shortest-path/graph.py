from collections import deque


def shortest_path(graph, start, end):
    """Find shortest path between start and end in an unweighted graph.

    Args:
        graph: dict mapping node to list of neighbor nodes
        start: starting node
        end: target node

    Returns:
        List of nodes forming the shortest path, or empty list if no path.
    """
    if start not in graph:
        return []

    visited = set()
    queue = deque([(start, 0)])
    visited.add(start)

    while queue:
        node, dist = queue.popleft()
        if node == end:
            return dist
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))

    return []
