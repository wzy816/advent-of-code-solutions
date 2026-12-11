"""Advent of Code 2026, Day 11, Part 2.

Problem
-------
The same little assembly program as part 1 -- one instruction per line, either
``acc = acc + X`` or ``acc = X - acc``, optionally guarded by ``if acc < Y``
or ``if acc > Y``.  The accumulator now holds a *location ID* (any integer,
including negative ones), and the program returns the item number stored
there.  We must count every location ID that makes the program end with the
item number 2026.

In the prose example there are exactly 40 such location IDs, all between 412
and 507.

Algorithm
---------
Let m_k(y) be the number of starting values that leave the accumulator equal
to ``y`` after the first ``k`` instructions; the answer is m_N(2026).  For the
empty program m_0(y) = 1 for every y.  An instruction acts on the *value*
side as a function g (a translation, a reflection ``y -> X - y``, or the
identity where the guard is false), so

    m_k(y) = sum over v with g(v) = y of m_{k-1}(v).

Each g is a bijection on a half-line and the identity elsewhere, and both the
half-line split point and g's effect are simple: the update only splits
intervals of values at the guard threshold and translates or reflects one
side.

The key observation is that m_k is a step function with integer breakpoints:
it is a weighted sum of indicators of integer intervals.  Storing a dictionary
``interval -> multiplicity`` and updating it instruction by instruction keeps
the representation exact, and intervals that end up identical are merged by
adding their weights.  On this input only about 40 distinct intervals ever
exist at once, so the whole run takes O(N * I) dictionary operations, where I
is that (small) number of intervals.

Why the weights never need to be enumerated: each instruction maps each value
interval bijectively, so a single interval of weights can stand for an
astronomically large set of location IDs.  Counting the weight covering 2026
at the end gives the answer exactly.
"""

import os
import re
import time

NEG_INF = float("-inf")
POS_INF = float("inf")


def parse_line(line):
    """Return (kind, operand, comparator, bound) for one instruction."""
    line = line.strip()
    condition = None
    if " if " in line:
        line, condition = line.split(" if ", 1)

    body = line[len("acc = "):]
    if body.startswith("acc + "):
        kind, operand = "add", int(body[len("acc + "):])
    else:
        kind, operand = "sub", int(body.split(" - acc")[0])

    comparator = bound = None
    if condition is not None:
        comparator, bound_text = re.fullmatch(
            r"acc (<|>) (-?\d+)", condition.strip()
        ).groups()
        bound = int(bound_text)
    return kind, operand, comparator, bound


def split_interval(interval, comparator, bound):
    """Split [lo, hi] into the (guard-true, guard-false) parts.

    Guards are strict, so for integers ``acc < Y`` means ``acc <= Y - 1`` and
    ``acc > Y`` means ``acc >= Y + 1``.  Either part may be empty (None).
    """
    lo, hi = interval
    if comparator == "<":
        true_part = (lo, min(hi, bound - 1))
        false_part = (max(lo, bound), hi)
    else:
        true_part = (max(lo, bound + 1), hi)
        false_part = (lo, min(hi, bound))

    if true_part[0] > true_part[1]:
        true_part = None
    if false_part[0] > false_part[1]:
        false_part = None
    return true_part, false_part


def step(weights, kind, operand, comparator, bound):
    """Apply one instruction to the step function of preimage counts."""
    updated = {}
    for (lo, hi), multiplicity in weights.items():
        if comparator is None:
            true_part, false_part = (lo, hi), None
        else:
            true_part, false_part = split_interval((lo, hi), comparator, bound)

        if true_part is not None:
            a, b = true_part
            if kind == "add":
                image = (a + operand, b + operand)
            else:
                image = (operand - b, operand - a)
            updated[image] = updated.get(image, 0) + multiplicity
        if false_part is not None:
            updated[false_part] = updated.get(false_part, 0) + multiplicity
    return updated


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    # Before any instruction every starting value maps to itself: one weight
    # covering the whole number line.
    weights = {(NEG_INF, POS_INF): 1}
    for line in lines:
        weights = step(weights, *parse_line(line))

    answer = sum(
        multiplicity
        for (lo, hi), multiplicity in weights.items()
        if lo <= 2026 <= hi
    )
    print(answer)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
