"""Advent of Code 2026, Day 7, Part 2 - Lava Flows.

Problem
-------
The same location instructions as Part 1 describe 2D points by three kinds of
facts:

    X is at 123,456             X has absolute coordinates (123, 456)
    Y is -2,+8 from X           Y = X + (-2, 8)
    Z is between X and Y        Z = (X + Y) / 2  (exactly halfway)

Part 2 asks for the location literally named X ("buried under a giant X").
Unlike Part 1's SHOVEL, X cannot be reached by simply propagating known
points: its component contains loops of midpoint relations that only a
simultaneous solve can untangle.  The component is also underdetermined as a
whole (738 points, rank 644), but the value of X itself is pinned down.

Algorithm
---------
Collect every instruction in X's connected component and turn each into one
linear equation per coordinate (the x and y systems share the same matrix and
are solved together with a two-column right-hand side).

A sparse Gaussian elimination keeps each equation as a dict of nonzero
coefficients keyed by variable, using Markowitz pivoting (pick the pivot that
minimises the fill-in estimate) and Fraction arithmetic so the answer is
exact.  The system has free variables, so they are set to zero and the pivot
variables are recovered by back-substitution; every free variable is then
perturbed once to confirm that none of them can move X (the puzzle guarantees
a unique X).  Finally all original equations are re-checked exactly.

Worst-case complexity is O(n^3) time and O(n^2) space for n locations, but the
sparse representation makes this input (n = 738) essentially linear in
practice.  Part 1's propagation remains the simpler tool when it suffices.
"""

import os
import re
import time
from collections import defaultdict
from fractions import Fraction

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")
TARGET = "X"


def parse(lines):
    """Turn each instruction into a tagged tuple."""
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


def component_of(constraints, target):
    """Names reachable from target through any instruction."""
    neighbours = defaultdict(set)
    for c in constraints:
        if c[0] == "from":
            _, a, _, _, b = c
            neighbours[a].add(b)
            neighbours[b].add(a)
        elif c[0] == "between":
            _, a, b, d = c
            neighbours[a] |= {b, d}
            neighbours[b] |= {a, d}
            neighbours[d] |= {a, b}

    seen = {target}
    stack = [target]
    while stack:
        u = stack.pop()
        for v in neighbours[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return sorted(seen)


def build_system(constraints, names):
    """Rows are {column: coefficient}; returns rows, RHS and names index."""
    index = {name: i for i, name in enumerate(names)}
    rows = []
    rhs = []  # (x value, y value) of each equation
    for c in constraints:
        if c[0] == "at":
            _, name, x, y = c
            if name not in index:
                continue
            rows.append({index[name]: Fraction(1)})
            rhs.append((Fraction(x), Fraction(y)))
        elif c[0] == "from":
            _, name, dx, dy, base = c
            if name not in index:
                continue
            rows.append({index[name]: Fraction(1), index[base]: Fraction(-1)})
            rhs.append((Fraction(dx), Fraction(dy)))
        else:
            _, mid, a, b = c
            if mid not in index:
                continue
            rows.append(
                {
                    index[mid]: Fraction(2),
                    index[a]: Fraction(-1),
                    index[b]: Fraction(-1),
                }
            )
            rhs.append((Fraction(0), Fraction(0)))
    return rows, rhs, index


def eliminate(rows, rhs, n):
    """Sparse Gaussian elimination to row echelon form.

    Returns the pivot pairs (column, row) in the order they were created; the
    remaining columns are free.  Fraction arithmetic keeps everything exact.
    """
    active = set(range(len(rows)))
    remaining = set(range(n))
    pivots = []

    while active and remaining:
        # Markowitz score: (column nonzeros - 1) * (sparsest candidate row - 1).
        column_rows = defaultdict(list)
        for ri in active:
            for col in rows[ri]:
                if col in remaining:
                    column_rows[col].append(ri)
        best = None
        for col, ris in column_rows.items():
            score = (len(ris) - 1) * (min(len(rows[ri]) for ri in ris) - 1)
            if best is None or score < best[0]:
                best = (score, col, ris)
        if best is None:
            break

        _, pivot_col, candidates = best
        pivot_row = min(candidates, key=lambda ri: len(rows[ri]))
        prow = rows[pivot_row]
        pv = prow[pivot_col]
        if pv != 1:
            for col in prow:
                prow[col] /= pv
            rhs[pivot_row] = (rhs[pivot_row][0] / pv, rhs[pivot_row][1] / pv)

        # Eliminate this column from every other still-active row.
        for ri in list(active):
            if ri == pivot_row:
                continue
            row = rows[ri]
            if pivot_col not in row:
                continue
            factor = row[pivot_col]
            for col, value in prow.items():
                new_value = row.get(col, Fraction(0)) - factor * value
                if new_value == 0:
                    row.pop(col, None)
                else:
                    row[col] = new_value
            rhs[ri] = (
                rhs[ri][0] - factor * rhs[pivot_row][0],
                rhs[ri][1] - factor * rhs[pivot_row][1],
            )

        pivots.append((pivot_col, pivot_row))
        active.discard(pivot_row)
        remaining.discard(pivot_col)

    return pivots, remaining


def back_substitute(rows, rhs, pivots, free_values, free_cols):
    """Solve for pivot variables given values for the free columns."""
    values_x = {col: Fraction(0) for col in free_cols}
    values_y = {col: Fraction(0) for col in free_cols}
    for col, value in free_values.items():
        values_x[col] = value
        values_y[col] = Fraction(0)

    # Pivots were created in increasing dependency order; undo them backwards.
    for pivot_col, ri in reversed(pivots):
        sx, sy = rhs[ri]
        for col, coef in rows[ri].items():
            if col == pivot_col:
                continue
            if col in values_x:
                sx -= coef * values_x[col]
                sy -= coef * values_y[col]
        values_x[pivot_col] = sx
        values_y[pivot_col] = sy
    return values_x, values_y


def verify(constraints, index, values_x, values_y):
    """Check every instruction in the component against a candidate solution."""
    for c in constraints:
        if c[0] == "at":
            _, name, x, y = c
            if name in index:
                assert values_x[index[name]] == x and values_y[index[name]] == y
        elif c[0] == "from":
            _, name, dx, dy, base = c
            if name in index:
                assert values_x[index[name]] - values_x[index[base]] == dx
                assert values_y[index[name]] - values_y[index[base]] == dy
        else:
            _, mid, a, b = c
            if mid in index:
                assert (
                    2 * values_x[index[mid]]
                    == values_x[index[a]] + values_x[index[b]]
                )
                assert (
                    2 * values_y[index[mid]]
                    == values_y[index[a]] + values_y[index[b]]
                )


def solve_for(constraints, target):
    """Return the exact (x, y) coordinates of target."""
    names = component_of(constraints, target)
    rows, rhs, index = build_system(constraints, names)
    pivots, free_cols = eliminate(rows, rhs, len(names))

    free_values = {}
    values_x, values_y = back_substitute(rows, rhs, pivots, free_values, free_cols)
    answer = (values_x[index[target]], values_y[index[target]])

    # The puzzle promises a unique X: no free variable may move it.
    for free_col in free_cols:
        vx, vy = back_substitute(rows, rhs, pivots, {free_col: Fraction(1)}, free_cols)
        assert vx[index[target]] == answer[0]
        assert vy[index[target]] == answer[1]

    verify(constraints, index, values_x, values_y)
    return answer


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    x, y = solve_for(parse(data), TARGET)
    assert x.denominator == 1 and y.denominator == 1, "answer is not integral"
    print(f"{int(x)},{int(y)}")


if __name__ == "__main__":
    start_time = time.perf_counter()
    # main("input_demo.txt")  # Part 2 has no example of its own.
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
