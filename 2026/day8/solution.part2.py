"""Advent of Code 2026, Day 8, Part 2 - Word Pass, longer string.

Problem
-------
This is the same string-extension problem as part 1: start from a seed, and at
step N append the N characters beginning at the Nth character (1-based),
reversed.  The password is read from the resulting string.

The change is that 100000000000000 is added to the password start, so the
requested position is around 10^14 and the extended string is far too large to
build.  For the example (seed ``abcde``, original start 60, length 8), the new
start is 100000000000060 and the required password is ``edebcaac``.

Algorithm
---------
Let L(n) = len(seed) + n(n+1)/2 be the length after n steps, and let p be a
1-based position.  If p is inside the block appended by step n, then
p = L(n-1) + j with 1 <= j <= n.  That block is the reverse of the substring
at positions n..2n-1, so the character is the one at position 2n-j in the
previous string.  Thus

    p -> 2n + L(n-1) - p

maps a character in the new block back to the string before that step.  For
p > len(seed), take the smallest n with L(n) >= p (binary search), apply the
map, and repeat until p is a seed position.  Each iteration replaces p by
O(sqrt(p)), so only O(log log p) iterations are needed.  Time is
O(log p * log log p) and space is O(1).
"""

import os
import re
import time

OFFSET = 100000000000000

SEED_RE = re.compile(r"Seed:\s*(\S+)")
START_RE = re.compile(r"Password start:\s*(\d+)")
LENGTH_RE = re.compile(r"Password length:\s*(\d+)")


def parse(data):
    text = "\n".join(data)
    return (
        SEED_RE.search(text).group(1),
        int(START_RE.search(text).group(1)),
        int(LENGTH_RE.search(text).group(1)),
    )


def step_for_position(p, seed_len):
    """Smallest n >= 1 with seed_len + n(n+1)/2 >= p."""
    lo, hi = 1, 1
    while seed_len + hi * (hi + 1) // 2 < p:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if seed_len + mid * (mid + 1) // 2 >= p:
            hi = mid
        else:
            lo = mid + 1
    return lo


def char_at(p, seed):
    """Return the p-th (1-based) character without building the string."""
    seed_len = len(seed)
    while p > seed_len:
        n = step_for_position(p, seed_len)
        length_before = seed_len + (n - 1) * n // 2
        # p was in step n's reversed block; reflect it into the prior string.
        p = 2 * n + length_before - p
    return seed[p - 1]


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    seed, start, length = parse(data)
    start += OFFSET
    print("".join(char_at(start + i, seed) for i in range(length)))


if __name__ == "__main__":
    start_time = time.perf_counter()
    # main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
