"""Advent of Code 2026, Day 9, Part 2 - Peaceful Parlor, one closed loop.

Problem
-------
The input is the same board as part 1: ``#`` obstructions, intact trace tiles
``| - F 7 L J`` and damaged tiles ``.``.  Every trace connects in exactly two
directions (``|`` up/down, ``-`` left/right, ``F`` down/right, ``7`` down/left,
``L`` up/right, ``J`` up/left) and no trace touches an obstruction or the edge
of the board.

Part 1 deduced the shapes that were forced locally and printed the cost of the
partially repaired board.  Part 2 requires repairing **every** remaining
damaged tile so that all traces together form one single closed loop, then
printing the same weighted print time.  For the larger worked example the
completed loop is::

    F7F-7F7F-7
    |||FJ||L7|
    ||||FJL-J|
    |LJLJF---J
    L--7#L---7
    F--JF-7F7|
    |F7#L7||||
    |||F7|LJLJ
    |||||L---7
    LJLJL----J

and it costs 2663193 microseconds.  A tile's cost is its base time (``|`` 2,
``-`` 3, ``F`` 5, ``7`` 7, ``L`` 11, ``J`` 13) multiplied by
``1 + row + 1000 * col`` (0-based).

Algorithm
---------
1. Constraint propagation, exactly as in part 1, fixes every tile whose shape
   is locally forced (no shape touches a forbidden direction while every
   forced direction is connected).
2. The remaining damaged tiles are completed by backtracking.  A cell is
   assigned one of the six shapes, which immediately forces or forbids the
   matching direction on its neighbours; a queue-style pass repeats until no
   candidate list shrinks.  A disjoint-set structure tracks the connections
   already committed.  An edge that would close a cycle is only allowed when it
   is the last edge of the whole board (so the cycle spans every trace tile);
   any earlier cycle would be a separate loop that could never be joined.
   Branching always picks the undecided tile with the fewest candidates.

Each propagation pass is O(cells) and each search node copies O(cells) state.
The search is exponential in the worst case, but the forced-shape propagation
and the "no premature loop" rule leave only a small tree for these inputs
(the real board settles in a few hundred nodes).
"""

import os
import sys
import time

# Direction bits.
U, D, L, R = 1, 2, 4, 8
ALL4 = U | D | L | R
OPPOSITE = {U: D, D: U, L: R, R: L}
DELTA = {U: (-1, 0), D: (1, 0), L: (0, -1), R: (0, 1)}

# name, directions it connects, base print time
SHAPES = [
    ("|", U | D, 2),
    ("-", L | R, 3),
    ("F", D | R, 5),
    ("7", D | L, 7),
    ("L", U | R, 11),
    ("J", U | L, 13),
]
MASK_OF = {name: mask for name, mask, _ in SHAPES}
BASE = {name: base for name, _, base in SHAPES}


def parse(data):
    """Drop the trailing blank line and return the grid as rows of characters."""
    return [line for line in data if line]


def repair(grid):
    """Part 1: return the grid with every locally forced damaged tile filled in."""
    grid = [list(row) for row in grid]
    height, width = len(grid), len(grid[0])
    changed = True
    while changed:
        changed = False
        for r in range(height):
            for c in range(width):
                if grid[r][c] != ".":
                    continue
                forced = forbidden = 0
                for d, (dr, dc) in DELTA.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < height and 0 <= nc < width):
                        forbidden |= d
                    elif grid[nr][nc] == "#":
                        forbidden |= d
                    elif grid[nr][nc] != ".":
                        if MASK_OF[grid[nr][nc]] & OPPOSITE[d]:
                            forced |= d
                        else:
                            forbidden |= d
                candidates = [
                    name
                    for name, mask, _ in SHAPES
                    if not (mask & forbidden) and (mask & forced) == forced
                ]
                if len(candidates) == 1:
                    grid[r][c] = candidates[0]
                    changed = True
    return ["".join(row) for row in grid]


def total_time(grid):
    """Sum base print time times position factor over every trace tile."""
    total = 0
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile in BASE:
                total += BASE[tile] * (1 + r + 1000 * c)
    return total


class LoopSolver:
    """Fill the remaining damaged tiles so all traces form one closed loop."""

    def __init__(self, grid):
        self.grid = [list(row) for row in grid]
        self.height = len(self.grid)
        self.width = len(self.grid[0])

        # Only non-obstruction cells participate in the loop.
        self.index = {}
        self.cells = []
        for r in range(self.height):
            for c in range(self.width):
                if self.grid[r][c] != "#":
                    self.index[(r, c)] = len(self.cells)
                    self.cells.append((r, c))
        self.n = len(self.cells)
        self.char = [self.grid[r][c] for r, c in self.cells]

        self.assigned = [0] * self.n  # shape mask, or 0 if still damaged
        self.req = [0] * self.n  # directions the tile must connect
        self.forbidden = [0] * self.n  # directions the tile must not connect

        # Disjoint set of cells already joined by committed trace segments.
        self.parent = list(range(self.n))
        self.size = [1] * self.n
        self.degree = [0] * self.n
        self.edges = set()
        self.cycle_edges = 0
        self.assigned_count = 0

        self.ok = self._init()

    def _init(self):
        """Fix intact tiles, commit their edges and seed the damaged tiles."""
        for i, ch in enumerate(self.char):
            if ch != ".":
                self.assigned[i] = MASK_OF[ch]
                self.assigned_count += 1
        for i, (r, c) in enumerate(self.cells):
            mask = self.assigned[i]
            if not mask:
                continue
            for b in (U, D, L, R):
                nb = self._neighbor(r, c, b)
                if mask & b:
                    if nb is None:
                        return False
                    if self.char[nb] == ".":
                        self.req[nb] |= OPPOSITE[b]
                    if not self._add_edge(i, nb):
                        return False
                elif nb is not None and self.char[nb] == ".":
                    self.forbidden[nb] |= OPPOSITE[b]
        return self.propagate()

    # -- disjoint set ----------------------------------------------------
    def _find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def _union(self, a, b):
        a, b = self._find(a), self._find(b)
        if a == b:
            return
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]

    # -- grid helpers ----------------------------------------------------
    def _neighbor(self, r, c, direction):
        dr, dc = DELTA[direction]
        nr, nc = r + dr, c + dc
        if 0 <= nr < self.height and 0 <= nc < self.width and self.grid[nr][nc] != "#":
            return self.index[(nr, nc)]
        return None

    def candidates(self, i):
        """Shapes still possible for cell i."""
        req, forbidden = self.req[i], self.forbidden[i]
        return [
            (name, mask, base)
            for name, mask, base in SHAPES
            if not (mask & forbidden) and (mask & req) == req
        ]

    # -- core constraint propagation -------------------------------------
    def _add_edge(self, u, v):
        if u > v:
            u, v = v, u
        key = (u, v)
        if key in self.edges:
            return True
        if self._find(u) == self._find(v):
            # A cycle is only legal as the final edge of the single loop.
            if (
                len(self.edges) + 1 != self.n
                or self.size[self._find(u)] != self.n
                or self.cycle_edges >= 1
            ):
                return False
            self.cycle_edges += 1
        else:
            self._union(u, v)
        self.edges.add(key)
        self.degree[u] += 1
        self.degree[v] += 1
        return self.degree[u] <= 2 and self.degree[v] <= 2

    def assign(self, i, mask):
        """Fix cell i to shape mask and push the consequences to neighbours."""
        if self.assigned[i]:
            return self.assigned[i] == mask
        self.assigned[i] = mask
        self.assigned_count += 1
        r, c = self.cells[i]
        for b in (U, D, L, R):
            nb = self._neighbor(r, c, b)
            if mask & b:
                if nb is None:
                    return False
                if self.char[nb] == ".":
                    if self.assigned[nb] and not (self.assigned[nb] & OPPOSITE[b]):
                        return False
                    self.req[nb] |= OPPOSITE[b]
                elif not (MASK_OF[self.char[nb]] & OPPOSITE[b]):
                    return False
                if not self._add_edge(i, nb):
                    return False
            elif nb is not None and self.char[nb] == ".":
                self.forbidden[nb] |= OPPOSITE[b]
        return True

    def restrict(self, i):
        """Shrink cell i's candidates; assign it if only one shape survives."""
        while True:
            candidates = self.candidates(i)
            if not candidates:
                return False
            if len(candidates) == 1:
                return self.assign(i, candidates[0][1])
            common = ALL4
            union_bits = 0
            for _, mask, _ in candidates:
                common &= mask
                union_bits |= mask
            add_req = common & ~self.req[i]
            add_forbidden = (~union_bits) & ALL4 & ~self.forbidden[i]
            if not add_req and not add_forbidden:
                return True
            self.req[i] |= add_req
            self.forbidden[i] |= add_forbidden

    def propagate(self):
        """Run restrict() over all undecided cells until nothing changes."""
        changed = True
        while changed:
            changed = False
            for i in range(self.n):
                if self.char[i] != "." or self.assigned[i]:
                    continue
                before = (self.req[i], self.forbidden[i], self.assigned[i])
                if not self.restrict(i):
                    return False
                if (self.req[i], self.forbidden[i], self.assigned[i]) != before:
                    changed = True
        return True

    # -- search ----------------------------------------------------------
    def solved(self):
        if self.assigned_count != self.n or self.cycle_edges != 1:
            return False
        root = self._find(0)
        return all(self._find(i) == root for i in range(self.n))

    def pick(self):
        """Most-constrained undecided cell."""
        best, best_count = None, 99
        for i in range(self.n):
            if self.char[i] == "." and not self.assigned[i]:
                count = len(self.candidates(i))
                if count < best_count:
                    best, best_count = i, count
                    if count == 2:
                        break
        return best, best_count

    def copy(self):
        clone = LoopSolver.__new__(LoopSolver)
        clone.grid = self.grid
        clone.height = self.height
        clone.width = self.width
        clone.index = self.index
        clone.cells = self.cells
        clone.n = self.n
        clone.char = self.char
        clone.assigned = self.assigned[:]
        clone.req = self.req[:]
        clone.forbidden = self.forbidden[:]
        clone.parent = self.parent[:]
        clone.size = self.size[:]
        clone.degree = self.degree[:]
        clone.edges = set(self.edges)
        clone.cycle_edges = self.cycle_edges
        clone.assigned_count = self.assigned_count
        clone.ok = True
        return clone

    def search(self):
        if not self.propagate():
            return None
        if self.solved():
            return self
        i, _ = self.pick()
        if i is None:
            return None
        for _, mask, _ in self.candidates(i):
            child = self.copy()
            if child.assign(i, mask):
                found = child.search()
                if found is not None:
                    return found
        return None

    def to_grid(self):
        names = {mask: name for name, mask, _ in SHAPES}
        out = [row[:] for row in self.grid]
        for i, (r, c) in enumerate(self.cells):
            if self.char[i] == ".":
                out[r][c] = names[self.assigned[i]]
        return ["".join(row) for row in out]


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    solver = LoopSolver(repair(parse(data)))
    if not solver.ok:
        raise RuntimeError("initial board is inconsistent")
    result = solver.search()
    if result is None:
        raise RuntimeError("no single-loop completion found")
    print(total_time(result.to_grid()))


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    start_time = time.perf_counter()
    # main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
