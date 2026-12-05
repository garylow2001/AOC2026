#!/usr/bin/env python3
"""Scaffold a new day folder:  python3 new_day.py 2  -> creates day02/

Creates:
  dayXX/
    solution.py  (from template)
    input.txt    (empty, paste your puzzle input here)
    sample.txt   (empty, paste the example from the problem here)
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent

SOLUTION_TEMPLATE = '''"""Day DAY02 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path


def part1(lines: list[str]):
    raise NotImplementedError("part1 not implemented yet")


def part2(lines: list[str]):
    raise NotImplementedError("part2 not implemented yet")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "input"
    path = Path(__file__).parent / ("sample.txt" if mode.startswith("s") else "input.txt")
    lines = path.read_text().strip().splitlines()

    try:
        print(f"part1 ({path.name}):", part1(lines))
    except NotImplementedError as e:
        print(f"part1 skipped: {e}")
    try:
        print(f"part2 ({path.name}):", part2(lines))
    except NotImplementedError as e:
        print(f"part2 skipped: {e}")


if __name__ == "__main__":
    main()
'''


def scaffold(day: int) -> Path:
    if not 1 <= day <= 25:
        raise ValueError("day must be 1-25")
    target = ROOT / f"day{day:02d}"
    target.mkdir(exist_ok=True)
    sol = target / "solution.py"
    if not sol.exists():
        sol.write_text(SOLUTION_TEMPLATE.replace("DAY02", f"{day:02d}"))
    for name, placeholder in [
        ("input.txt", "<paste your puzzle input here>\n"),
        ("sample.txt", "<paste the example input from the problem description here>\n"),
    ]:
        p = target / name
        if not p.exists():
            p.write_text(placeholder)
    return target


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        print(__doc__)
        sys.exit(1)
    target = scaffold(int(sys.argv[1]))
    print(f"Scaffolded {target}/")
    print(f"  {target}/solution.py")
    print(f"  {target}/input.txt  <- paste your input")
    print(f"  {target}/sample.txt <- paste example")
    print(f"Run: python3 {target}/solution.py sample")
    print(f"Run: python3 {target}/solution.py input")


if __name__ == "__main__":
    main()
