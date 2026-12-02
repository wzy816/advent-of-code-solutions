"""2026 Day 2, part 2 — Fulminating Farmland: greedily rearranged program.

Problem
    The robot starts on a red waypoint and follows a program of color letters,
    moving forward to the next waypoint of the instructed color. The letters may
    be rearranged but not changed. The Elves' trick is to always give, at each
    step, whichever remaining instruction moves the robot furthest (same color
    is 6, and the other colors are 1..5 in cycle order). Compute the total
    distance of the rearranged program.
    Example "rybryb" becomes "rrbbyy" and travels 6+6+4+6+4+6 = 32.

Algorithm
    Keep counts of the six colors. Repeatedly pick the remaining color whose
    forward distance from the current color is largest, add that distance, and
    decrement the count. Because each target color has a distinct distance from
    a fixed current color, the choice is unique.
    O(n) time for n instructions (six checks per step), O(1) space.
"""

import os
import time

COLORS = "roygbv"


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().strip()

    counts = [data.count(color) for color in COLORS]
    current = 0  # red
    total = 0

    for _ in range(len(data)):
        best_color = None
        best_distance = -1
        for color_index in range(6):
            if counts[color_index] == 0:
                continue
            distance = (color_index - current) % 6
            if distance == 0:
                distance = 6
            if distance > best_distance:
                best_distance = distance
                best_color = color_index

        total += best_distance
        counts[best_color] -= 1
        current = best_color

    print(total)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
