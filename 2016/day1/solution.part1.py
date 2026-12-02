"""2016 Day 1, part 1 — No Time for a Taxicab.

Problem
    Input is one comma-separated list of moves like "R2, L3": turn 90 degrees
    right or left, then walk that many blocks. Starting at (0, 0) facing north,
    report the Manhattan distance (|x| + |y|) of the final position.
    Examples: "R2, L3" -> 5, "R2, R2, R2" -> 2, "R5, L5, R5, R3" -> 12.

Algorithm
    Straight simulation. A direction index over (N, E, S, W) is rotated by
    +1/-1 per turn, modulo 4, and each move shifts one axis.
    O(n) time over the moves, O(1) extra space.
"""

import os

# North, East, South, West
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().strip()

    steps = [s.strip() for s in data.split(",") if s.strip()]

    x, y, d = 0, 0, 0
    for step in steps:
        turn, blocks = step[0], int(step[1:])
        d = (d + 1) % 4 if turn == "R" else (d - 1) % 4
        dx, dy = DIRS[d]
        x += dx * blocks
        y += dy * blocks

    print(abs(x) + abs(y))


if __name__ == "__main__":
    # main("input_demo.txt")
    main("input.txt")
