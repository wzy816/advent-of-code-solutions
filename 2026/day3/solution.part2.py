"""2026 Day 3, part 2 — Foggy Forest: count squares at any rotation.

Problem
    Same tree grid as part 1, but now the four trees may form a square at any
    rotation, not just one aligned with the grid.  Count every such square.
    Example: a completely full 7x7 grid contains 196 squares (91 grid-aligned
    plus 105 rotated), and
        #.###
        .##.#
        ##.##
        .#.#.
        .##.#
    contains 5 squares.

Algorithm
    A square is fixed by its two diagonals: for a pair of opposite corners
    p and q, the other two corners are the midpoint plus/minus half of the
    diagonal rotated 90 degrees:
        ((px+qx - (qy-py))/2, (py+qy + (qx-px))/2)   and the mirror.
    On integer coordinates these are integral exactly when the four coordinate
    values sum to an even number, so only such pairs can be diagonals.  Put
    every tree in a set, try every pair as a diagonal, and count the pairs
    whose two other corners are trees too.  Each square is found once per
    diagonal, so halve the count.
    O(T^2) time and O(T) space for T trees.
"""

import os
import time


def count_squares(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    trees = {
        (row, column)
        for row, line in enumerate(lines)
        for column, char in enumerate(line)
        if char == "#"
    }
    points = list(trees)

    diagonals = 0
    for i, (px, py) in enumerate(points):
        for qx, qy in points[i + 1:]:
            # Integral other corners require an even coordinate sum.
            if (px + py + qx + qy) & 1:
                continue
            sx = px + qx
            sy = py + qy
            dx = qx - px
            dy = qy - py
            corner1 = ((sx - dy) // 2, (sy + dx) // 2)
            corner2 = ((sx + dy) // 2, (sy - dx) // 2)
            if corner1 in trees and corner2 in trees:
                diagonals += 1

    return diagonals // 2  # every square has two diagonals


def main(file_name):
    print(count_squares(file_name))


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")   # 5 squares
    main("input_demo2.txt")  # 196 squares, exercises rotated squares
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
