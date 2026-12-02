"""2026 Day 1, part 1 — Dusty Shed: the three most common IDs.

Problem
    Input is a list of container-ID numbers, one per line. Multiply together the
    three IDs that occur most often.
    Example list (from the puzzle) -> 76 * 57 * 43 = 186276.

Algorithm
    Count occurrences with collections.Counter, take the 3 largest by count and
    multiply them.
    O(n) time over the IDs, O(k) space for k distinct IDs.
"""

import os
from collections import Counter


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split()

    ids = [int(x) for x in data]
    top3 = Counter(ids).most_common(3)

    ans = 1
    for id_, count in top3:
        print(f"{id_}: {count} times")
        ans *= id_

    print(ans)


if __name__ == "__main__":
    # main("input_demo.txt")
    main("input.txt")
