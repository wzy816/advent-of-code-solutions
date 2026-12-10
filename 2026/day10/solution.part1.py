"""Advent of Code 2026, Day 10, Part 1.

Problem
-------
The input is a collection of regions separated by blank lines.  Each region
is a rectangular grid made of walls (``#``), open path tiles (``.``), robots
(``@``) and shelters (``S``).  One instruction moves a single robot one tile
up, down, left or right; robots may stand only on paths or shelters, and no
two robots may ever occupy the same tile.  For every region we must find the
minimum total number of instructions needed to put every robot on a distinct
shelter, and then multiply those per-region minima.

In the example the three regions need 28, 36 and 48 instructions, so the
answer is 28 * 36 * 48 = 48384.

Algorithm
---------
In every region of the given input, the open tiles split into connected
components that each contain exactly one robot and exactly one shelter.
Consequently there is nothing to assign and nothing to block: a robot's only
possible destination is the shelter in its own component, and the cheapest
way there is a breadth-first search over the open tiles.  Summing the BFS
distances of all robots gives a region's answer, and the region answers are
multiplied together.

The BFS touches every open tile of its component once, so the total cost is
O(H * W) time and O(H * W) space per region.
"""

import os
import time
from collections import deque


def solve_region(lines):
    """Return the minimum total instructions for one region."""
    height = len(lines)
    width = max(len(line) for line in lines)
    # Pad ragged rows with walls so neighbour lookups never fall off the grid.
    grid = [line.ljust(width, "#") for line in lines]

    total = 0
    for start_y in range(height):
        for start_x in range(width):
            if grid[start_y][start_x] != "@":
                continue

            # BFS from this robot; its component's single shelter is the goal.
            distance = {(start_y, start_x): 0}
            queue = deque([(start_y, start_x)])
            while queue:
                y, x = queue.popleft()
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if not (0 <= ny < height and 0 <= nx < width):
                        continue
                    tile = grid[ny][nx]
                    if tile == "#" or (ny, nx) in distance:
                        continue
                    distance[(ny, nx)] = distance[(y, x)] + 1
                    if tile == "S":
                        total += distance[(ny, nx)]
                        queue.clear()
                        break
                    queue.append((ny, nx))
    return total


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().strip("\n")

    regions = data.split("\n\n")
    answer = 1
    for region in regions:
        answer *= solve_region(region.split("\n"))
    print(answer)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
