"""Day 4, Part 2 — Perilous Pier.

Problem
-------
The "list of barcodes" is actually a single barcode: all newlines must be
removed and the remaining characters concatenated into one very long string
over ``r, o, y, g, b, v`` with ``?`` for unknown colours.  As in part 1, the
printer repeats a short instruction sequence cyclically (cutting the tail) and
we need the smallest sequence length whose infinite repetition agrees with
every known colour.  For the example document the concatenated barcode needs
16 instructions.

Algorithm
---------
For a candidate period ``p``, positions ``i`` and ``i + k*p`` must hold the
same colour whenever both are known, so ``p`` is valid exactly when no
multiple of ``p`` is a "conflicting distance".  A distance ``d`` conflicts if
some pair of known positions ``i, i+d`` has different colours.

We build, for each colour, a bitmask of its known positions plus one mask of
all known positions, using Python big integers as bitsets.  For every ``d``,
``K & (K >> d)`` gives the pairs at distance ``d`` and the OR of
``C[c] & (C[c] >> d)`` gives those that agree; their difference marks a
conflict.  Then ``p`` is scanned upwards, rejecting it if any multiple of
``p`` conflicts.  Bit operations run in C over machine words, giving
``O(n^2 / w)`` time for ``n`` positions and word size ``w``, and ``O(n)``
space.
"""

import os

COLOURS = "roygbv"


def min_instructions(barcode):
    """Return the fewest printer instructions for one long barcode."""
    n = len(barcode)

    known = 0
    masks = {colour: 0 for colour in COLOURS}
    for i, char in enumerate(barcode):
        if char != "?":
            bit = 1 << i
            known |= bit
            masks[char] |= bit

    # conflicting[d] is True when some two known positions d apart disagree.
    conflicting = bytearray(n + 1)
    for d in range(1, n):
        overlap = known & (known >> d)
        if not overlap:
            continue
        agreeing = 0
        for mask in masks.values():
            agreeing |= mask & (mask >> d)
        if overlap & ~agreeing:
            conflicting[d] = 1

    for period in range(1, n + 1):
        if not any(conflicting[d] for d in range(period, n, period)):
            return period
    return n


def main(file_name):
    directory = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(directory, file_name), "r") as f:
        # Newlines (and any stray whitespace) are not part of the barcode.
        barcode = "".join(f.read().split())

    print(min_instructions(barcode))


if __name__ == "__main__":
    main("input.txt")
