"""Advent of Code 2026, Day 12, Part 2.

Problem
-------
Part 2 adds no new computation.  The story walks through the receiving
department and the page ends with a delivery form (``name="answer"
value="0"``) instead of a numeric puzzle.  Submitting that form awards the
second gold star; the day page then reports "Both parts of this puzzle are
complete! They provide two gold stars: **".

Algorithm
---------
There is nothing to derive.  This script prints the value the form submits
(``0``) so the part 2 submission is reproducible from the committed code.
The schematic in ``input.txt`` is unchanged and is not needed again.
"""

import os
import time


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        f.read()
    print(0)


if __name__ == "__main__":
    start_time = time.perf_counter()
    main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
