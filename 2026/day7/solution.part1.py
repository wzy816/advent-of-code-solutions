"""Advent of Code 2026, Day 7, Part 1 - Lava Flows.

Problem
-------
The input is a list of instructions that locate 2D points with unique
uppercase-letter names.  Three forms occur:

    X is at 123,456             X has absolute coordinates (123, 456)
    Y is -2,+8 from X           Y = X + (-2, 8)
    Z is between X and Y        Z = (X + Y) / 2  (exactly halfway)

The instructions contain many unrelated locations.  We must compute the
coordinates of the point named SHOVEL.  The worked example locates SHOVEL at
10185,13797.

Algorithm
---------
Constraint propagation.  Start from every "is at" fact, then repeatedly apply
each relative or midpoint rule whenever enough of its points are already
known (a "from" rule needs one endpoint, a "between" rule needs two of the
three points).  Coordinates are kept as fractions so exact half-way points
stay exact.  Each successful application learns at least one new point, so
there are at most O(n) passes over O(m) instructions: O(n*m) time and O(n)
space, where n is the number of distinct locations and m the number of
instructions.
"""

import os
import re
import time
from fractions import Fraction

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(lines):
    """Turn each instruction into a tuple tagged by its kind."""
    constraints = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = AT_RE.match(line)
        if m:
            constraints.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
            continue
        m = FROM_RE.match(line)
        if m:
            constraints.append(
                ("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4))
            )
            continue
        m = BETWEEN_RE.match(line)
        if m:
            constraints.append(("between", m.group(1), m.group(2), m.group(3)))
            continue
        raise ValueError(f"unrecognised instruction: {line!r}")
    return constraints


def solve(constraints):
    """Propagate known coordinates until nothing new can be derived."""
    known = {}

    def set_point(name, x, y):
        p = (Fraction(x), Fraction(y))
        if name in known:
            if known[name] != p:
                raise ValueError(f"conflicting coordinates for {name}")
            return False
        known[name] = p
        return True

    changed = True
    while changed:
        changed = False
        for c in constraints:
            if c[0] == "at":
                _, name, x, y = c
                changed |= set_point(name, x, y)
            elif c[0] == "from":
                _, y_name, dx, dy, x_name = c
                if x_name in known and y_name not in known:
                    x, y = known[x_name]
                    changed |= set_point(y_name, x + dx, y + dy)
                elif y_name in known and x_name not in known:
                    x, y = known[y_name]
                    changed |= set_point(x_name, x - dx, y - dy)
            else:
                _, z_name, x_name, y_name = c
                if z_name in known:
                    zx, zy = known[z_name]
                    if x_name in known and y_name not in known:
                        x, y = known[x_name]
                        changed |= set_point(y_name, 2 * zx - x, 2 * zy - y)
                    elif y_name in known and x_name not in known:
                        x, y = known[y_name]
                        changed |= set_point(x_name, 2 * zx - x, 2 * zy - y)
                if x_name in known and y_name in known and z_name not in known:
                    x1, y1 = known[x_name]
                    x2, y2 = known[y_name]
                    changed |= set_point(z_name, (x1 + x2) / 2, (y1 + y2) / 2)
    return known


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    known = solve(parse(data))
    x, y = known["SHOVEL"]
    assert x.denominator == 1 and y.denominator == 1, "answer is not integral"
    print(f"{int(x)},{int(y)}")


if __name__ == "__main__":
    start_time = time.perf_counter()
    # main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
