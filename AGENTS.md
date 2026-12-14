# AGENTS.md

Advent of Code solver. One instruction — `solve <year> day <n>` — means: read
the puzzle, write the solution, run it on the real input, and submit **both
parts** until the site confirms each one.

## Workflow

```sh
Y=2026; N=1; D=$Y/day$N
python3 tools/aoc.py get  https://adventofcode.com/$Y/day/$N -o /tmp/day.html   # puzzle
python3 tools/aoc.py get  https://adventofcode.com/$Y/day/$N/input -o $D/input.txt
cp -r template $D                                                                # scaffold
```

1. **Part 1** — extract the first `<article>` from `/tmp/day.html`; its example
   input goes to `$D/input_demo.txt`. Write `$D/solution.part1.py` against the
   demo, confirm it reproduces the example answer printed in the prose, then run
   on `input.txt`.
2. **Submit** `python3 tools/aoc.py submit https://adventofcode.com/$Y/day/$N/answer 1 <answer>`
   — must print `That's the right answer!`
3. **Part 2** — re-fetch the day page (the second `<article>` only appears once
   part 1 is solved), write `solution.part2.py`, verify on its demo, run on
   `input.txt`, submit with level `2`.
4. **Done** — report both answers plus the day's two stars.
5. **Commit** — run the check below, then
   `git add $D && git commit -m "add $Y day$N"`.

Stop after part 2 unless asked for more. If a puzzle is ambiguous (e.g. counts
tied at the "top three" boundary), the submit response is the arbiter.

## Review — pre-commit check

- Demo input reproduces the prose example; `input.txt` is the real download.
- Both answers came from the committed scripts on `input.txt`, and the site
  replied `That's the right answer!` for each level.
- `git status` shows only that day's files — no cookies, no `.cache/`.

## Rules

- **Never search the web for a puzzle's solution, spoilers, or known answer.**
  No `web_search`/`web_fetch` for anything but the puzzle itself; solve from the
  puzzle text and your own code. A remembered answer is not a derivation — if
  code did not produce it, it does not count.
- One instruction means the whole job: don't stop at a printed answer, submit it.
- The submit response is the only accepted proof of correctness.

## Layout

`YYYY/dayN/`: `input.txt`, `input_demo.txt`, `solution.part1.py`,
`solution.part2.py`. Templates live in `template/`.

## Conventions

- Python 3, stdlib only; resolve files relative to the script, as `template/` does.
- `main(file_name)` reads the file, prints the answer.
- Every solution starts with a docstring that explains it to a reader who has
  not seen the puzzle:
  1. **Problem** — what the input is, what must be computed, and the example's
     expected result.
  2. **Algorithm** — the approach in a sentence or two, plus the data structures
     and complexity (e.g. `O(n) time, O(k) space`).
- Comment non-obvious steps inline; skip narrating `for` loops.
- Never invent an answer: it must come from running code on real input.

## Site access

`tools/aoc.py` wraps curl: it sends `cookie.json` and, on the WAF's `202`
challenge, relaunches headless Chrome (`--no-sandbox`, throwaway profile in
`.cache/`) to re-mint the `aws-waf-token`, saves it, and retries once.

- `get <url> [-o file]`, `submit <url> <level> <answer>`, `refresh`.
- `cookie.json`, `cookie.txt`, `.cache/` are gitignored; never print cookie values.
- If refresh fails, the `session` cookie itself is dead — ask for a fresh
  browser export of `cookie.json`; do not retry curl with different UAs.

## Calendar screenshots

`python3 tools/calendar_shot.py <year>` loads the logged-in calendar in headless
Chrome and writes its artwork, cropped to the ink box at 2x, to
`<year>/calendar.png`. Some years animate the calendar (2026: the train); `--delay`
chooses the frame. Then add `## <year>` and `![](./<year>/calendar.png)` to
`README.md`.
