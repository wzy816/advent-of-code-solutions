"""Day 6, Part 1 — Obscured Airfield.

Problem
-------
The input is an instruction manual for a square grid of lights.  Each line
``A-B,C,D`` says that light ``A`` is wired to lights ``B``, ``C`` and ``D``;
the grid's wiring is exactly the orthogonal adjacency of an ``n x n`` grid
(so edges connect cells that share a side, and connections are symmetric).
The IDs are arbitrary labels, so the task is to recover the grid layout and
report the ID of the light in the middle cell.

For the example manual the lights form a 3x3 grid and the middle light is 6.

Algorithm
---------
The four corners of a square grid are exactly the vertices of degree 2.  Pick
one corner ``c0`` and the corner ``c1`` that lies ``n - 1`` steps away (a
corner on a neighbouring side; the diagonally opposite corner is ``2(n-1)``
away).  In grid coordinates with ``c0 = (0, 0)`` and ``c1 = (n-1, 0)``, BFS
distances give, for every light ``v``,

    d0 = x + y                  d1 = (n-1-x) + y

so ``x = (d0 - d1 + n - 1) / 2`` and ``y = d0 - x``.  The middle light is the
one placed at ``((n-1)/2, (n-1)/2)``.  Two BFS traversals cost ``O(V + E)``
time and ``O(V)`` space.

For an even ``n`` there is no single middle cell; the puzzle's grids are odd.
"""

import os
from collections import deque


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


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        adj = parse(f)

    n = int(round(len(adj) ** 0.5))

    # Corners have degree 2; the two on a common side are n - 1 apart.
    corners = [v for v in adj if len(adj[v]) == 2]
    c0 = corners[0]
    d0 = distances(adj, c0)
    c1 = next(c for c in corners if c != c0 and d0[c] == n - 1)
    d1 = distances(adj, c1)

    # x = (d0 - d1 + n - 1) / 2; y follows from d0 = x + y.
    mid = (n - 1) // 2
    for v in adj:
        x = (d0[v] - d1[v] + n - 1) // 2
        y = d0[v] - x
        if (x, y) == (mid, mid):
            print(v)
            return


if __name__ == "__main__":
    main("input.txt")
