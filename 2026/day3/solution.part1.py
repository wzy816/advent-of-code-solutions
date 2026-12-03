"""2026 Day 3, part 1 — Foggy Forest: count grid-aligned squares of trees.

Problem
    The input is a grid of trees ('#') and ground ('.').  Count every square
    whose four corners are trees and whose sides follow the grid axes.  Any
    side length is allowed, and the same four trees count once.
    Example map
        #.#.#
        .....
        #.#.#
        .....
        #.#.#
    contains 5 squares: four of side 2 and one of side 4.

Algorithm
    Treat each row as a bitmask of its tree columns.  For a vertical gap d,
    two trees in rows r and r+d form a horizontal side of a square exactly
    when their columns are d apart, because then the other two corners are
    also trees.  For each row pair, `shared & (shared >> d)` selects the
    columns c where both rows have trees at c and c+d; counting its set bits
    counts the squares of that gap between those rows.
    O(R^2 * C/word) time with Python big integers, O(R * C/word) space.
"""

import os
import time


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    rows = []
    for line in lines:
        mask = 0
        for column, char in enumerate(line):
            if char == "#":
                mask |= 1 << column
        rows.append(mask)

    total = 0
    for gap in range(1, len(rows)):
        for top in range(len(rows) - gap):
            shared = rows[top] & rows[top + gap]
            # Pair columns c and c+gap; each pair is the top edge of a square.
            total += bin(shared & (shared >> gap)).count("1")

    print(total)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
