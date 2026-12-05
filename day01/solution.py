"""Day 01 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path




def part1(lines: list[str]):
    """
    Thoughts:
    we can just build a frequency map, key=ID value=frequency
    Sort the key value pair by frequency (need to reverse)
    Get top 3 most frequent
    Multiply them together
    """
    freq_map = dict()
    for l in lines:
        if l in freq_map:
            freq_map[l] += 1
        else:
            freq_map[l] = 1
    sorted_map = sorted(freq_map.items(),key=lambda x:x[1],reverse=True)
    acc = 1
    for i in range(3):
        acc *= int(sorted_map[i][0])
    return acc


def part2(lines: list[str]):
    """
    Thoughts:
    same as above but don't need to reverse
    """
    freq_map = dict()
    for l in lines:
        if l in freq_map:
            freq_map[l] += 1
        else:
            freq_map[l] = 1
    sorted_map = sorted(freq_map.items(),key=lambda x:x[1])
    acc = 1
    for i in range(3):
        acc *= int(sorted_map[i][0])
    return acc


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
