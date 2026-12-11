"""Advent of Code 2026, Day 11, Part 1.

Problem
-------
The input is a small assembly program, one instruction per line, written for
a machine with a single register called the accumulator (``acc``).  Each line
is either ``acc = acc + X`` (add ``X``) or ``acc = X - acc`` (replace ``acc``
with ``X - acc``).  A line may carry one optional guard,
``if acc < Y`` or ``if acc > Y``; when the guard is false the instruction is
skipped.  Starting with ``acc = 2026``, run every instruction once, top to
bottom, and report the final value.

In the prose example the program turns 2026 into 3545.

Algorithm
---------
Parse each line into (operation, operand, optional condition), then execute
them in order while keeping the accumulator in a variable.  The program is
tiny, so this is a single O(n) pass over the instructions with O(1) extra
space.
"""

import os
import re
import time


def parse_line(line):
    """Return (kind, operand, comparator, bound) for one instruction."""
    condition = None
    if " if " in line:
        line, condition = line.split(" if ", 1)

    match = re.fullmatch(r"acc = (.+)", line.strip())
    body = match.group(1)
    if body.startswith("acc + "):
        kind, operand = "add", int(body[len("acc + "):])
    else:
        amount, _ = body.split(" - acc")
        kind, operand = "sub", int(amount)

    comparator = bound = None
    if condition is not None:
        comparator, bound_text = re.fullmatch(r"acc (<|>) (-?\d+)", condition.strip()).groups()
        bound = int(bound_text)
    return kind, operand, comparator, bound


def run(program, start):
    """Execute the parsed program once and return the final accumulator."""
    acc = start
    for kind, operand, comparator, bound in program:
        if comparator == "<" and not acc < bound:
            continue
        if comparator == ">" and not acc > bound:
            continue
        if kind == "add":
            acc += operand
        else:
            acc = operand - acc
    return acc


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    program = [parse_line(line) for line in lines]
    print(run(program, 2026))


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
