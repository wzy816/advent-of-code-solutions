"""2016 Day 1, part 2 — first location visited twice.

Problem
    Same walk as part 1, but HQ is the first block entered a second time; the
    answer is that block's Manhattan distance from (0, 0).
    Example: "R8, R4, R4, R8" -> 4 (the return leg crosses (4, 0)).

Algorithm
    Walk one block at a time instead of jumping whole strides, keeping visited
    coordinates in a set; stop at the first coordinate already in it.
    O(total blocks walked) time and space, i.e. O(sum of move lengths).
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
    seen = {(0, 0)}
    for step in steps:
        turn, blocks = step[0], int(step[1:])
        d = (d + 1) % 4 if turn == "R" else (d - 1) % 4
        dx, dy = DIRS[d]
        for _ in range(blocks):
            x += dx
            y += dy
            if (x, y) in seen:
                print(abs(x) + abs(y))
                return
            seen.add((x, y))


if __name__ == "__main__":
    # main("input_demo.txt")
    main("input.txt")
