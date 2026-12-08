"""Advent of Code 2026, Day 8, Part 1 - Word Pass.

Problem
-------
The input gives a seed string, a 1-based password start position, and a
password length::

    Seed: abcde
    Password start: 60
    Password length: 8

Starting from the seed, the string is extended in numbered steps.  At step N,
take the N characters beginning at the Nth character (1-based) of the current
string and append them in reverse order.  Repeat until the string is long
enough, then read ``length`` characters starting at ``start``.  For the
example above the password is ``dceacbed``.

Algorithm
---------
Simulate the steps directly, stopping once the string contains the last
password position.  Step N appends N characters, so after k steps the length
is ``len(seed) + k(k+1)/2`` and only O(sqrt(start + length)) steps are needed.
Each step copies at most O(sqrt(start + length)) characters, giving
O(start + length) total time and space.
"""

import os
import re
import time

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


def generate(seed, start, length):
    s = seed
    end = start + length - 1  # inclusive, 1-based
    step = 1
    while len(s) < end:
        begin = step - 1
        chunk = s[begin : begin + step]
        if len(chunk) < step:
            raise ValueError("string too short to take step %d" % step)
        s += chunk[::-1]
        step += 1
    return s[start - 1 : end]


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        data = f.read().split("\n")

    seed, start, length = parse(data)
    print(generate(seed, start, length))


if __name__ == "__main__":
    start_time = time.perf_counter()
    # main("input_demo.txt")
    main("input.txt")
    end_time = time.perf_counter()
    print(f"Execution time: {end_time - start_time:.5f} seconds")
