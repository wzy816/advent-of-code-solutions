"""Day 5, Part 2 — Rhythmic Factory.

Problem
-------
Same fancy microwave as Part 1, but now any number of button presses is
allowed.  The screen can show at most four digits (values ``0`` through
``9999``); if pressing a button would make the value exceed four digits, the
press does nothing and the display keeps its value.

We must sum every distinct value reachable from ``0`` after any number of
presses.

For the example buttons ``[9] [*9] [/2] [1->9] [oct] [bksp]`` the reachable
values sum to 35332647.

Algorithm
---------
The reachable values form a finite graph on the 10000 possible screen values.
A breadth-first search starts at ``0``; for each value it applies every button,
keeping results that stay at most four digits (results above four digits are
ignored because the press is a no-op).  Each value is enqueued once, so the
search is ``O(10000 * b)`` time and ``O(10000)`` space.
"""

import os
import re

LIMIT = 9999


def press(value, button):
    """Return the value shown after pressing ``button`` on ``value``."""
    kind, arg = button
    if kind == "digit":
        text = "0" if value == 0 else str(value)
        # A display of 0 is replaced by the digit rather than appended to.
        text = str(arg) if text == "0" else text + str(arg)
        return int(text)
    if kind == "mul":
        return value * arg
    if kind == "div":
        return value // arg
    if kind == "replace":
        a, b = arg
        return int(str(value).replace(str(a), str(b)))
    if kind == "oct":
        return int(oct(value)[2:])
    if kind == "bksp":
        return int(str(value)[:-1] or "0")
    raise ValueError(f"unknown button {button}")


def parse_buttons(line):
    """Turn ``[9] [*9] [1->9] ...`` into structured button descriptions."""
    buttons = []
    for token in re.findall(r"\[([^\]]+)\]", line):
        if token == "oct":
            buttons.append(("oct", None))
        elif token == "bksp":
            buttons.append(("bksp", None))
        elif token.startswith("*"):
            buttons.append(("mul", int(token[1:])))
        elif token.startswith("/"):
            buttons.append(("div", int(token[1:])))
        elif "->" in token:
            a, b = token.split("->")
            buttons.append(("replace", (int(a), int(b))))
        else:
            buttons.append(("digit", int(token)))
    return buttons


def main(file_name):
    file_path = os.path.abspath(__file__)
    directory = os.path.dirname(file_path)
    with open(os.path.join(directory, file_name), "r") as f:
        line = f.read().strip()

    buttons = parse_buttons(line)
    seen = {0}
    stack = [0]
    while stack:
        value = stack.pop()
        for button in buttons:
            nxt = press(value, button)
            if nxt > LIMIT:
                # A press that would overflow four digits is a no-op.
                continue
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)

    print(sum(seen))


if __name__ == "__main__":
    main("input.txt")
