"""Advent of Code 2026, Day 12, Part 1.

Problem
-------
The input is a schematic of a space-warping workshop.  Every room type has a
single-character name and two square diagrams of side S: a grid of room names
(its recursive layout) and a grid of walls (``#``) and floor (``.``) for a
mundane deployment.  Every mundane room has one doorway in the middle of each
of its four sides.

Starting from room ``T`` deployed recursively, the map is expanded eight times
(each expansion replaces a room name by that room's name grid), then every
name is replaced by its mundane shape.  For S = 19 that final map has side
19**10, far too large to build.  We must report the fewest orthogonal steps
from any floor cell in the leftmost column to any floor cell in the
rightmost column.

In the prose example (S = 5, eight expansions) the answer is 19472200.

Algorithm
---------
A block of level k is S**k cells wide and is built from an S x S grid of
level-(k-1) blocks.  Its boundary has S**(k-1) doorways per side, but only
the four middle ones matter for crossing it: the key structural property of
this schematic is that every other boundary doorway lies in a component that
never reaches a middle doorway, and no such "shadow" component connects a
block's left edge to its right edge.  This holds at level 2 for every room
type (the base case) and is preserved inductively, because a shadow crossing
of a parent would require a shadow left-to-right crossing inside one of its
children.

Consequently a whole block can be compressed to a 4 x 4 matrix: shortest
distances between its four middle doorways (left, top, right, bottom).  Level
1 is one mundane room, solved directly with BFS.  For higher levels we build a
graph whose nodes are the four middle doorways of each child block, add the
child's internal distances as edges, join facing doorways of adjacent children
with unit edges, and run Dijkstra between the parent's four middle doorways.

Finally, at the top (level 10) the usable start and end cells are the middle
left doorways of the 19 children along the left edge and the middle right
doorways of the 19 children along the right edge; a multi-source Dijkstra
gives the minimum.

Complexity: O(K * R * S**2 * log(S**2)), where K = 10 levels, R = number of
room types (36), S = 19.  The graph has only 4 * S**2 nodes, so this is
milliseconds.
"""

import heapq
import os
import re
import time
from collections import deque

EXPANSIONS = 8
INF = float("inf")


def parse_rooms(text):
    """Return {name: (name_grid, shape)} for every ``Room "X":`` block."""
    lines = text.split("\n")
    rooms = {}
    i = 0
    while i < len(lines):
        match = re.match(r'Room "(.)":', lines[i])
        if not match:
            i += 1
            continue
        name = match.group(1)
        i += 1
        while i < len(lines) and lines[i] == "":
            i += 1
        name_grid = []
        while i < len(lines) and lines[i] != "":
            name_grid.append(lines[i])
            i += 1
        while i < len(lines) and lines[i] == "":
            i += 1
        shape = []
        while i < len(lines) and lines[i] != "":
            shape.append(lines[i])
            i += 1
        rooms[name] = (name_grid, shape)
    return rooms


def door_matrix_from_shape(shape, middle):
    """4 x 4 doorway distances inside one mundane room, via BFS."""
    size = len(shape)
    doors = [
        (middle, 0),            # left
        (0, middle),            # top
        (middle, size - 1),     # right
        (size - 1, middle),     # bottom
    ]
    floor = {
        (r, c)
        for r in range(size)
        for c in range(size)
        if shape[r][c] == "."
    }
    matrix = [[INF] * 4 for _ in range(4)]
    for a, source in enumerate(doors):
        dist = {source: 0}
        queue = deque([source])
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (r + dr, c + dc)
                if nxt in floor and nxt not in dist:
                    dist[nxt] = dist[(r, c)] + 1
                    queue.append(nxt)
        for b, target in enumerate(doors):
            matrix[a][b] = dist.get(target, INF)
    return matrix


def build_block_graph(name_grid, child_matrices):
    """Graph of one block's children, each compressed to its four doorways.

    Node (i, j, d) is doorway d (0=L, 1=T, 2=R, 3=B) of the child at row i,
    column j.  Within a child, doorways are linked by the child's 4 x 4
    distance matrix; facing doorways of neighbouring children are adjacent
    cells and hence joined by an edge of weight 1.
    """
    n = len(name_grid)
    nodes = n * n * 4

    def node(i, j, d):
        return (i * n + j) * 4 + d

    adjacency = [[] for _ in range(nodes)]

    def add_edge(u, v, weight):
        adjacency[u].append((v, weight))
        adjacency[v].append((u, weight))

    for i in range(n):
        for j in range(n):
            child = name_grid[i][j]
            matrix = child_matrices[child]
            base = node(i, j, 0)
            for a in range(4):
                for b in range(a + 1, 4):
                    if matrix[a][b] < INF:
                        add_edge(base + a, base + b, matrix[a][b])
            if j + 1 < n:
                add_edge(base + 2, node(i, j + 1, 0), 1)
            if i + 1 < n:
                add_edge(base + 3, node(i + 1, j, 1), 1)
    return adjacency, node, n


def dijkstra(adjacency, sources):
    dist = [INF] * len(adjacency)
    heap = []
    for source in sources:
        dist[source] = 0
        heapq.heappush(heap, (0, source))
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, weight in adjacency[u]:
            nd = d + weight
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def block_door_matrix(name_grid, child_matrices):
    """4 x 4 middle-doorway distances for the composed block."""
    adjacency, node, n = build_block_graph(name_grid, child_matrices)
    middle = n // 2
    terminals = [
        node(middle, 0, 0),           # left
        node(0, middle, 1),           # top
        node(middle, n - 1, 2),       # right
        node(n - 1, middle, 3),       # bottom
    ]
    matrix = [[INF] * 4 for _ in range(4)]
    for a, terminal in enumerate(terminals):
        dist = dijkstra(adjacency, [terminal])
        for b, other in enumerate(terminals):
            matrix[a][b] = dist[other]
    return matrix


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        rooms = parse_rooms(f.read())

    size = len(next(iter(rooms.values()))[1])
    middle = size // 2

    # Level 1: one mundane room.
    matrices = {
        name: door_matrix_from_shape(shape, middle)
        for name, (_, shape) in rooms.items()
    }

    final_level = EXPANSIONS + 2  # level 1 is mundane; two more for width/height
    # Levels 2 .. final_level-1: compressed summaries of every room type.
    for _ in range(2, final_level):
        matrices = {
            name: block_door_matrix(name_grid, matrices)
            for name, (name_grid, _) in rooms.items()
        }

    # Top level: enter through any middle left doorway of the children in the
    # first column, leave through any middle right doorway in the last one.
    adjacency, node, n = build_block_graph(rooms["T"][0], matrices)
    sources = [node(i, 0, 0) for i in range(n)]
    targets = [node(i, n - 1, 2) for i in range(n)]
    dist = dijkstra(adjacency, sources)
    answer = min(dist[t] for t in targets)
    print(answer)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
