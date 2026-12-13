"""Edges point from caller to dependency."""
from collections import deque

GRAPH = {"checkout": ["orders"], "orders": ["inventory", "payment"],
         "inventory": ["stock"], "stock": [], "payment": []}


def rank(failed, graph=GRAPH):
    """Prefer failed nodes explaining the most other failures upstream."""
    reverse = {s: [] for s in graph}
    for caller, deps in graph.items():
        for dep in deps:
            reverse[dep].append(caller)
    result = []
    for candidate in sorted(failed):
        seen = {candidate}
        queue = deque(seen)
        while queue:
            for parent in reverse[queue.popleft()]:
                if parent in failed and parent not in seen:
                    seen.add(parent)
                    queue.append(parent)
        result.append(dict(service=candidate, explains=len(seen)-1))
    return sorted(result, key=lambda item: -item["explains"])
