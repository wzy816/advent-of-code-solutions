"""2026 Day 2, part 1 — Fulminating Farmland: distance along a color cycle.

Problem
    Waypoints repeat the six colors r, o, y, g, b, v forever, and the robot
    starts on a red one. The input is a program string of target colors; each
    instruction moves the robot forward to the very next waypoint of that color.
    The distance travelled is how many waypoints forward that is (1..6).
    Sum the distances for the whole program.
    Example program "obbvb" travels 1 + 3 + 6 + 1 + 5 = 16 waypoints.

Algorithm
    Map each color to its index 0..5 and track the robot's current index, both
    initially red (0). For a target t the forward distance is (t - cur) mod 6,
    with 0 meaning a full lap of 6. Add it and set cur = t.
    O(n) time for an n-character program, O(1) space.
"""

import os
import time

COLORS = "roygbv"
INDEX = {color: i for i, color in enumerate(COLORS)}


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().strip()

    total = 0
    current = 0  # red
    for target_color in data:
        target = INDEX[target_color]
        distance = (target - current) % 6
        if distance == 0:
            distance = 6  # next same-colored waypoint is one full cycle ahead
        total += distance
        current = target

    print(total)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
