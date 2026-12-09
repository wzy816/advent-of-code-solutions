"""Advent of Code 2026, Day 9, Part 1 - Peaceful Parlor.

Problem
-------
The input is a grid of mainboard tiles:

* ``#`` is an obstruction (no trace can connect to it),
* ``.`` is a damaged trace whose shape is unknown,
* ``|``, ``-``, ``F``, ``7``, ``L`` and ``J`` are intact trace shapes.

Every trace connects in exactly two directions and never touches an
obstruction or an off-board edge.  ``|`` joins up/down, ``-`` joins
left/right, ``F`` joins down/right, ``7`` joins down/left, ``L`` joins
up/right and ``J`` joins up/left.

A damaged tile can be repaired only when exactly one shape is consistent with
everything currently known about it.  For the larger worked example the
repaired board is::

    F7F-.....7
    |||F..|L..
    ..||FJL-..
    ...LJF-..J
    L..7#L..-7
    F..JF-.F7|
    |F7#L..|||
    |||F...JLJ
    ||||..---7
    LJLJL----J

Each printed trace costs a base time multiplied by a position factor of
``1 + row + 1000 * col`` (0-based).  Base times are ``|`` 2, ``-`` 3, ``F`` 5,
``7`` 7, ``L`` 11, ``J`` 13.  The answer is the total cost of every trace that
is either intact or forced by deduction; trailing ``.`` tiles and ``#`` tiles
contribute nothing.  The worked example totals 1853455 microseconds.

Algorithm
---------
Constraint propagation.  For a damaged cell, each direction is classified as
*forced* (an intact neighbour points back at it), *forbidden* (off-board, an
obstruction, or an intact neighbour that does not point back) or *unknown* (a
damaged neighbour).  A shape is a candidate when it uses no forbidden
direction and leaves no forced direction unconnected.  If exactly one shape
survives, the cell is repaired and its connections constrain its neighbours;
repeat until nothing changes.  Each pass is O(rows * cols) and the fixpoint is
reached after at most rows*cols repairs, so the running time is
O((rows*cols)^2) worst case with O(rows*cols) space.
"""

import os
import time

# The two directions each intact tile connects to, plus its print base time.
SHAPES = {
    "|": ({"u", "d"}, 2),
    "-": ({"l", "r"}, 3),
    "F": ({"d", "r"}, 5),
    "7": ({"d", "l"}, 7),
    "L": ({"u", "r"}, 11),
    "J": ({"u", "l"}, 13),
}
DIRS = {"u": (-1, 0), "d": (1, 0), "l": (0, -1), "r": (0, 1)}
OPPOSITE = {"u": "d", "d": "u", "l": "r", "r": "l"}


def parse(data):
    """Return the grid as a list of strings, dropping the trailing blank line."""
    return [line for line in data if line]


def repair(grid):
    """Deduce every shape that is forced, then return the settled grid."""
    grid = [list(row) for row in grid]
    height, width = len(grid), len(grid[0])
    changed = True
    while changed:
        changed = False
        for r in range(height):
            for c in range(width):
                if grid[r][c] != ".":
                    continue
                forced, forbidden = set(), set()
                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < height and 0 <= nc < width):
                        forbidden.add(d)  # off-board: nothing can connect
                    elif grid[nr][nc] == "#":
                        forbidden.add(d)
                    elif grid[nr][nc] != ".":  # an intact trace
                        if OPPOSITE[d] in SHAPES[grid[nr][nc]][0]:
                            forced.add(d)  # neighbour points back
                        else:
                            forbidden.add(d)  # neighbour refuses the link
                    # else: damaged neighbour, still unknown
                candidates = [
                    shape
                    for shape, (dirs, _) in SHAPES.items()
                    if not dirs & forbidden and not forced - dirs
                ]
                if len(candidates) == 1:
                    grid[r][c] = candidates[0]
                    changed = True
    return ["".join(row) for row in grid]


def total_time(grid):
    """Sum base print time times position factor over all intact/forced traces."""
    total = 0
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile in SHAPES:
                total += SHAPES[tile][1] * (1 + r + 1000 * c)
    return total


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    grid = repair(parse(data))
    print(total_time(grid))


if __name__ == "__main__":
    start_time = time.perf_counter()
    # main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
