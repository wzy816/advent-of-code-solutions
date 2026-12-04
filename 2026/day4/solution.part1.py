"""Day 4, Part 1 — Perilous Pier.

Problem
-------
Each line of the input is a damaged barcode: a string over the six colours
``r, o, y, g, b, v`` where ``?`` marks a position whose colour is unknown.
A barcode printer is given a sequence of instructions (one colour each) and
repeats it cyclically until the requested length is filled; the tail of the
last repetition is simply cut off.  Unknown positions may come out as any
colour, so a sequence works iff, for every two known positions that fall on
the same offset within the sequence, their colours agree.  For each barcode we
need the length of the shortest such sequence; the answer is the sum of those
lengths over all barcodes.

For the example list the lengths are 3, 2, 5, 4, 1, 1, totalling 16.

Algorithm
---------
For a barcode of length ``L`` try candidate period lengths ``p = 1, 2, ...``.
A period works when no residue class ``i mod p`` contains two different known
colours; a dict remembers the colour seen per residue.  The first working ``p``
is the minimum.  Complexity is ``O(L^2)`` time and ``O(L)`` space per barcode,
which is tiny for these short barcodes.
"""

import os


def min_instructions(barcode):
    """Return the fewest printer instructions that can produce ``barcode``."""
    length = len(barcode)
    for period in range(1, length + 1):
        fixed = {}
        works = True
        for i, colour in enumerate(barcode):
            if colour == "?":
                continue
            residue = i % period
            previous = fixed.get(residue)
            if previous is not None and previous != colour:
                works = False
                break
            fixed[residue] = colour
        if works:
            return period
    # Every position is fixed and the whole barcode is needed, so this is
    # never reached; kept as a safe fallback.
    return length


def main(file_name):
    directory = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(directory, file_name), "r") as f:
        barcodes = [line.strip() for line in f if line.strip()]

    total = sum(min_instructions(barcode) for barcode in barcodes)
    print(total)


if __name__ == "__main__":
    main("input.txt")
