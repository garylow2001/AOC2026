# Advent of Code 2026 — Python

Scaffolding only, no solutions. You implement each day yourself.

## Layout

```text
AOC2026/
  new_day.py      # scaffolder: python3 new_day.py <N>
  day01/
    solution.py   # your code for the day
    sample.txt    # example input from the problem statement
    input.txt     # your personal puzzle input (paste it here)
  day02/
    ...
```

## Workflow (per day)

1. Scaffold (already done for day 1, run for future days):
   ```bash
   python3 new_day.py 2
   ```
2. Paste inputs:
   - Example from the problem description → `dayXX/sample.txt`
   - Your puzzle input (from adventofcode.com "Get your puzzle input") → `dayXX/input.txt`
3. Edit `dayXX/solution.py`:
   - `lines` is already a `list[str]` — convert as needed (ints, grid, etc.)
   - Implement `part1()`, then `part2()` when unlocked
4. Run:
   ```bash
   python3 day01/solution.py sample   # test against example
   python3 day01/solution.py input    # run on real input (default)
   # or:
   python3 day01/solution.py
   ```

`solution.py` handles `sample` vs `input` via `sys.argv[1]` and prints both parts (skips any part you haven't implemented yet).

## Tips

- Each day is self-contained — no shared helpers.
- Real inputs differ per user — don't copy someone else's `input.txt`.
- `input.txt` currently contains a placeholder. Replace the whole file with your download.

## Git

```bash
git init
git add .gitignore README.md new_day.py day01/solution.py day01/sample.txt
# decide if you want to commit input.txt (many people gitignore it)
git commit -m "scaffold AoC 2026"
```
