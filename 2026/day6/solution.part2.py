"""Day 6, Part 2 — Obscured Airfield, orientation.

Problem
-------
The input describes a square grid of lights by listing, for some lights, which
other lights they are wired to (orthogonal neighbours in the grid).  Part 1
recovered the grid layout; now the grid may be rotated, reflected and moved as
a whole.  We are told the final coordinates of the lights with IDs 1, 2 and 3,
which pins down the orientation, and must report the coordinates of light 2026.

In the prose example (a 3x3 grid) lights 1, 2 and 3 are placed at 11,20,
10,22 and 12,20, which puts light 7 at 12,22.

Algorithm
---------
Recover integer grid coordinates exactly as in Part 1 (two BFS runs from
adjacent degree-2 corners).  Any symmetry of the square grid is one of the
eight dihedral maps ``(x, y) -> (+-x, +-y)`` or their coordinate swaps,
followed by a translation.  For each of the eight maps, translate so light 1
lands on its given coordinate and keep the map under which lights 2 and 3 also
land correctly; then apply it to light 2026.  Three non-collinear pivots make
the solution unique.  Cost is two BFS traversals, ``O(V + E)`` time and
``O(V)`` space, plus eight constant-time checks.
"""

import os
from collections import deque

# Final coordinates from the puzzle prose.
TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
# The prose example uses a much smaller grid.
DEMO_TARGETS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}


def parse(manual):
    """Build an undirected adjacency map from the manual's lines."""
    adj = {}
    for line in manual:
        line = line.strip()
        if not line:
            continue
        head, tail = line.split("-")
        a = int(head)
        for token in tail.split(","):
            b = int(token)
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
    return adj


def distances(adj, start):
    """BFS distances from ``start`` over the unweighted grid graph."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for w in adj[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                queue.append(w)
    return dist


def layout(adj):
    """Recover an integer (x, y) for every light, up to grid symmetries."""
    n = int(round(len(adj) ** 0.5))
    corners = [v for v in adj if len(adj[v]) == 2]
    c0 = corners[0]
    d0 = distances(adj, c0)
    # The corner on a neighbouring side is n-1 away; the opposite one 2(n-1).
    c1 = next(c for c in corners if c != c0 and d0[c] == n - 1)
    d1 = distances(adj, c1)
    coords = {}
    for v in adj:
        x = (d0[v] - d1[v] + n - 1) // 2
        coords[v] = (x, d0[v] - x)
    return coords


def symmetries(point):
    """The eight dihedral images of a grid point."""
    x, y = point
    return [
        (x, y), (x, -y), (-x, y), (-x, -y),
        (y, x), (y, -x), (-y, x), (-y, -x),
    ]


def solve(adj, targets, answer_id):
    """Return the final coordinates of ``answer_id``."""
    coords = layout(adj)
    for index in range(8):
        dx = targets[1][0] - symmetries(coords[1])[index][0]
        dy = targets[1][1] - symmetries(coords[1])[index][1]

        def place(light):
            sx, sy = symmetries(coords[light])[index]
            return sx + dx, sy + dy

        if place(2) == targets[2] and place(3) == targets[3]:
            return place(answer_id)
    raise ValueError("no grid symmetry matches the three pivot lights")


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        adj = parse(f)

    x, y = solve(adj, TARGETS, 2026)
    print(f"{x},{y}")


if __name__ == "__main__":
    main("input.txt")
