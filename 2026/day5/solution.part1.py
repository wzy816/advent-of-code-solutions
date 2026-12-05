"""Day 5, Part 1 — Rhythmic Factory.

Problem
-------
A "fancy microwave" starts with ``0`` on its screen and has a set of unusual
buttons (the puzzle input).  The buttons are:

``[A]``      append the digit(s) ``A`` (``0`` is replaced instead of appended),
``[*A]``     multiply the display by ``A``,
``[/A]``     integer-divide the display by ``A`` (round down),
``[A->B]``   replace every digit ``A`` in the display with digit ``B``,
``[oct]``    replace the display with the decimal digits of its octal form,
``[bksp]``   drop the rightmost digit (a single digit becomes ``0``).

We must sum every distinct value reachable with at most three presses starting
from ``0``.

For the example buttons ``[9] [*9] [/2] [1->9] [oct] [bksp]`` the reachable
values sum to 4268.

Algorithm
---------
Breadth-first search over (value, presses used) with a set of values, expanding
each state by every button while fewer than three presses have been made.
Because the depth is capped at 3, the search is ``O(b^3)`` time and
``O(b^3)`` space for ``b`` buttons, which is at most a few thousand values here.
"""

import os
import re


def press(value, button):
    """Return the value shown after pressing ``button`` on ``value``."""
    kind, arg = button
    if kind == "digit":
        text = "0" if value == 0 else str(value)
        # Replace a lone leading zero rather than appending to it.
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
    frontier = {0}
    for _ in range(3):
        nxt = set()
        for value in frontier:
            for button in buttons:
                nxt.add(press(value, button))
        seen |= nxt
        frontier = nxt

    print(sum(seen))


if __name__ == "__main__":
    main("input.txt")
