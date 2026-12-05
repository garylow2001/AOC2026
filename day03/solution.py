"""Day 03 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path


def part1(lines: list[str]):
    """
    thoughts:
    We can count the number of squares starting from the biggest square that can fit NxN,
    slide it across width and height (2 for loops) and count how many times #s appear in all 4 corners
    iterate from NxN -> N-1xN-1 -> ... -> 1x1.
    """
    NR, NC = len(lines), len(lines[0])
    # biggest square possible have sides = min of NR NC
    count = 0
    N = min(NR,NC)
    for i in range(1,N):
        for r in range(NR-i):
            # r = uppleft corner x coord
            for c in range(NC-i):
                # c = uppleft corner y coord
                # check all 4 corners
                if lines[r][c] == lines[r+i][c] == lines[r][c+i] == lines[r+i][c+i] == "#":
                    count += 1
    return count
                


def part2(lines: list[str]):
    """
    thoughts:
    we now need to factor in rotations, we can find all permutations of them knowing (dx,dy)
    anchoring from the topleft point.
    lets say topleft is (1,1) and we are considering square of size 2:
    -basic square is (dx,dy) = (0,2) where we can take (1,1) + (0,2) to get (1,3) [topright]
    and (1,1) + (2,0) = (3,1) [bottomleft] and (1,1) + (2,2) = (3,3) [bottomright]
    -rotations of 1 degree is (dx,dy) = (1,1) [note that dx+dy must equal side length]
    (1,1) + (1,1) = (2,2) [topright], (1,1) + (+1,-1) = (2,0) [bottomleft], (1,1) + (+2,0) = (3,1) [bottomright]
    - patterns: topright = (+dx,+dy), bottomleft = (+dy,-dx), bottomright = (+dx+dy, +dy-dx)
    - note that for the starting rotation and ending rotation they are same (0,2) and (2,0) produce same square rotations
    so we need to loop thru combinations from (0,n) to (n-1,1) for each side n

    additional notes:
    need do boundary checks
    we cant loop through size N (min NR NC) anymore, with rotations we may fit bigger squares
    """
    NR, NC = len(lines), len(lines[0])
    count = 0
    N = max(NR,NC)
    for i in range(1,N):
        for r in range(NR):
            for c in range(NC):
                for dx in range(i):
                    dy = i - dx
                    # (r,c), i = uppleft coord, sq size
                    # topleft check
                    topleft = r < NR and c < NC and lines[r][c] == "#"
                    # topright check
                    topright = r+dx < NR and c+dy < NC and lines[r+dx][c+dy] == "#"
                    # bottomleft check
                    bottomleft = r+dy < NR and c-dx >= 0 and lines[r+dy][c-dx] == "#"
                    # bottomright check
                    bottomright = r+dx+dy < NR and c+dy-dx >= 0 and c+dy-dx < NC and lines[r+dx+dy][c+dy-dx] == "#"
                    if topleft and topright and bottomleft and bottomright:
                        print(r,c,dx,dy)
                        count += 1
    return count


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
