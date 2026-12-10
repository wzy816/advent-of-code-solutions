"""Advent of Code 2026, Day 10, Part 2.

Problem
-------
The input is a collection of regions separated by blank lines.  Each region
is a rectangular grid of walls (``#``), open path tiles (``.``), robots (``@``)
and shelters (``S``).  This time instructions are broadcast: one instruction
tells *every* robot in the region to move one tile up, down, left or right.
A robot that cannot move in that direction (because the target tile is a
crystal) simply stays put; robots standing in shelters still obey and may
leave them again.  For each region we need the minimum number of broadcast
instructions after which all robots are simultaneously on shelters, and we
multiply those minima over the regions.

In the example the three regions need 21, 16 and 34 instructions, so the
answer is 21 * 16 * 34 = 11424.

Algorithm
---------
The open tiles of every region in the input split into connected components
that each contain exactly one robot and one shelter, so robots can never
block one another and a region's state is just the tuple of the robots'
positions.  A broadcast instruction applies the same direction to all of
them, which makes the state graph the product of the robots' small automata.

We search that graph with A*.  The admissible heuristic is the largest exact
two-robot distance: for every pair of robots, a reverse breadth-first search
over the pair's position product gives how many further instructions that
pair needs to reach both of its shelters; any broadcast word solving the whole
region must also solve every pair, so the maximum over pairs is a lower bound.
Because the heuristic is consistent, the first time A* removes the
all-shelters state the distance is optimal.

Building all pair tables costs O(sum over pairs s_i * s_j) time and memory,
where s_i is the size of robot i's component; the A* search itself is
exponential in the number of robots in the worst case but is tiny here.
"""

import heapq
import itertools
import os
import time
from collections import deque

# Down, up, right, left.
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def parse_region(lines):
    """Turn one region into a list of per-robot automata.

    Each automaton is described by its start and goal cell index and by
    ``trans[d][i]``: the cell reachable from cell ``i`` with direction ``d``
    (or ``i`` itself when a crystal blocks the way).
    """
    height = len(lines)
    width = max(len(line) for line in lines)
    grid = [line.ljust(width, "#") for line in lines]

    robots = []
    seen = [[False] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if grid[y][x] == "#" or seen[y][x]:
                continue

            # Flood-fill one connected component of open tiles.
            queue = deque([(y, x)])
            seen[y][x] = True
            cells = []
            while queue:
                cy, cx = queue.popleft()
                cells.append((cy, cx))
                for dy, dx in DIRECTIONS:
                    ny, nx = cy + dy, cx + dx
                    if not (0 <= ny < height and 0 <= nx < width):
                        continue
                    if grid[ny][nx] == "#" or seen[ny][nx]:
                        continue
                    seen[ny][nx] = True
                    queue.append((ny, nx))

            index = {cell: i for i, cell in enumerate(cells)}
            start = goal = None
            for cell in cells:
                if grid[cell[0]][cell[1]] == "@":
                    start = index[cell]
                elif grid[cell[0]][cell[1]] == "S":
                    goal = index[cell]
            if start is None or goal is None:
                continue

            trans = []
            for dy, dx in DIRECTIONS:
                row = []
                for i, (cy, cx) in enumerate(cells):
                    target = (cy + dy, cx + dx)
                    row.append(index[target] if target in index else i)
                trans.append(row)
            robots.append({"start": start, "goal": goal, "trans": trans,
                           "size": len(cells)})
    return robots


def pair_tables(robots):
    """Exact distance-to-goal for every pair of robots' combined automaton."""
    tables = []
    for i, j in itertools.combinations(range(len(robots)), 2):
        first, second = robots[i], robots[j]
        size_first, size_second = first["size"], second["size"]

        # Predecessor lists let us run the pair BFS backwards from the goal.
        pre_first = [[[] for _ in range(size_first)] for _ in range(4)]
        pre_second = [[[] for _ in range(size_second)] for _ in range(4)]
        for d in range(4):
            for a in range(size_first):
                pre_first[d][first["trans"][d][a]].append(a)
            for b in range(size_second):
                pre_second[d][second["trans"][d][b]].append(b)

        total = size_first * size_second
        distance = [-1] * total
        goal_state = first["goal"] * size_second + second["goal"]
        distance[goal_state] = 0
        queue = deque([goal_state])
        while queue:
            state = queue.popleft()
            a, b = divmod(state, size_second)
            next_distance = distance[state] + 1
            for d in range(4):
                for prev_a in pre_first[d][a]:
                    base = prev_a * size_second
                    for prev_b in pre_second[d][b]:
                        previous = base + prev_b
                        if distance[previous] == -1:
                            distance[previous] = next_distance
                            queue.append(previous)

        tables.append((i, j, distance, size_second))
    return tables


def heuristic(tables, state):
    """Largest two-robot lower bound on the remaining instructions."""
    bound = 0
    for i, j, distance, size_second in tables:
        remaining = distance[state[i] * size_second + state[j]]
        if remaining == -1:
            return -1  # This pair can never both reach its shelters.
        if remaining > bound:
            bound = remaining
    return bound


def solve_region(robots):
    """Minimum broadcast instructions for one region."""
    if not robots:
        return 0
    count = len(robots)
    starts = tuple(robot["start"] for robot in robots)
    goals = tuple(robot["goal"] for robot in robots)
    trans = [robot["trans"] for robot in robots]
    tables = pair_tables(robots)

    start_bound = heuristic(tables, starts)
    heap = [(start_bound, 0, starts)]
    best = {starts: 0}
    while heap:
        _, steps, state = heapq.heappop(heap)
        if state == goals:
            return steps
        if steps > best.get(state, steps):
            continue
        for d in range(4):
            following = tuple(trans[i][d][state[i]] for i in range(count))
            if following == state:
                continue  # Every robot is blocked; the instruction is wasted.
            next_steps = steps + 1
            if next_steps >= best.get(following, next_steps + 1):
                continue
            bound = heuristic(tables, following)
            if bound == -1:
                continue
            best[following] = next_steps
            heapq.heappush(heap, (next_steps + bound, next_steps, following))
    raise RuntimeError("no broadcast solution for a region")


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().strip("\n")

    answer = 1
    for region in data.split("\n\n"):
        answer *= solve_region(parse_region(region.split("\n")))
    print(answer)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
