"""2026 Day 1, part 2 — the three least common IDs.

Problem
    Same ID list as part 1, but multiply together the three IDs that occur least
    often.
    Example: counts 55 -> 1, 45 -> 2, 78 -> 3, so 55 * 45 * 78 = 193050.

Algorithm
    Count occurrences with collections.Counter, sort by count ascending, take the
    first 3 and multiply them.
    O(n + k log k) time for k distinct IDs, O(k) space.
"""

import os
from collections import Counter


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split()

    ids = [int(x) for x in data]
    least3 = sorted(Counter(ids).items(), key=lambda kv: kv[1])[:3]

    ans = 1
    for id_, count in least3:
        print(f"{id_}: {count} times")
        ans *= id_

    print(ans)


if __name__ == "__main__":
    # main("input_demo.txt")
    main("input.txt")
