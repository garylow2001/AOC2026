"""Day 07 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path

from fractions import Fraction


def part1(lines: list[str]):
    """
    Thoughts:
    we can just start from all the "at" and build a known set
    we push the frontier of the coordinates we know (and the known set) by evaluating "from" and "between"
    in both clauses we can simply consider whether the reference points in these clauses are in "at"/known set
    then we can extend the "at" set with the target and its coordinate from the clause after evaluating
    """
    # parse
    soln_map = {"at":{}, "between":[], "from":[]}
    for line in lines:
        line_split = line.split(" ")
        point = line_split[0]
        if "at" in set(line_split):
            x, y = line_split[-1].split(",")
            soln_map["at"][point] = (x,y)
        if "between" in set(line_split):
            p1, p2 = line_split[-1], line_split[-3]
            soln_map["between"].append((point,(p1,p2)))
        if "from" in set(line_split):
            p1, coord = line_split[-1], line_split[-3]
            soln_map["from"].append((point,p1,coord.split(",")))
    # solve all the "at", then "from" and "between", growing the frontier of knowns
    # print(soln_map)
    known = set([at for at in soln_map['at']])
    print(known)
    prev_known_count = 0
    curr_known_count = len(known)
    while prev_known_count < curr_known_count:
        prev_known_count = curr_known_count
        for fr in soln_map["from"]:
            target, ref, coord_delta = fr
            if ref in known:
                dx, dy = coord_delta # it has +/- inside like +17, -161
                x, y = soln_map["at"][ref]
                new_x = int(x) + int(dx[1:]) if dx[0] == "+" else int(x) - int(dx[1:])
                new_y = int(y) + int(dy[1:]) if dy[0] == "+" else int(y) - int(dy[1:])
                soln_map["at"][target] = (str(new_x), str(new_y))
                known.add(target)
                # print("from", target, new_x, new_y)
        for bet in soln_map["between"]:
            target, pair = bet
            p1, p2 = pair
            if p1 in known and p2 in known:
                p1x, p1y = soln_map["at"][p1]
                p2x, p2y = soln_map["at"][p2]
                new_x = (int(p1x) + int(p2x)) //2
                new_y = (int(p1y) + int(p2y)) //2
                soln_map["at"][target] = (str(new_x), str(new_y))
                known.add(target)
                # print("bet", target, new_x, new_y)
        curr_known_count = len(known)
    return soln_map["at"]["SHOVEL"]


def part2(lines: list[str]):
    """
    Thoughts

    Thoughts part 1:
    applying part1 solution is inadequate here, we reach a point where we cannot grow the set past 238 elements/791 elements
    reading: https://www.reddit.com/r/adventofcode/comments/1yez2i0/2026_day_7_part_2_why_your_solution_for_part_2/
    we should consider cases such as:
    1. By transitivity if we know 2/3 points in the between clause or 1/2 points in the from clause we can find the target in that clause
    2. A between B and C, D between B and E, C between D and E, we know A and D we can find the rest
    We need to apply some sort of resolver to recursively find out what info is needed and start working from there.
    Meaning to say we recursively look at X and its downstream dependencies until we reach known coordinates and work up from there.
    say X -> B and C -> (B dep on D,E and C dep on F,G) -> D,E,F,G ...
    but how????

    Thoughts part 2:
    the above does not solve because we reach a point where we may have 2 statements where A and B are unknowns and dependent on each other.
    However we know that we can solve it by systems of linear equation (in this case order 2)
    What I realise here is that every statement/line is essentially an equation:
    1. A is at 10606,13707 -> A = (10606,13707)         == A = (10606,13707) 
    2. B is +17,-161 from A -> B = A + (17,-161)        == -A + B = (17,-161) 
    3. D is between E and B -> D = (E+B)//2             == -B + 2D - E = (0,0)
    And from linear algebra we know that system of linear equations can be solved using an augmented matrix
    we first need to manipulate the equation to be in the form [variables] = [constant] as with ^^^ above
    we thus have this matrix:
    [1, 0, 0, 0, 0] = 10606, 13707
    [-1, 1, 0, 0, 0] = 17, -161
    [0, -1, 0, 2, 1] = 0, 0
    NOTES:
    1. for the constants usually we solve for 1 dimension, how do we solve for 2?
    NGL I asked claude here for how do we do it. key intuition here is that both dimensions scale with the rest of the unknowns
    e.g. 2x = (6,6) -> x = (3,3), so we can just represent the 2 dimensions as 2 separate columns
    2. we also know from linear algebra that as long as there are more linearly indep equations than unknowns, there is a unique solution
    3. we use fractions so that no rounding error
    SOLUTION:
    1. Parse and find how many variables we have
    2. Build the augmented matrix for each line (the order of vars follows index of the list)
    3. solve using gauss-jordan elimination. refresher: https://www.statlect.com/matrix-algebra/Gauss-Jordan-elimination
    4. find index of X -> find coord of X from last 2 cols


    POST-COMPLETION Note:
    this took really long, each pass of c was about 0.5s -> it took a few minutes to run the whole thing.
    further optimizations prob include using a math library and np to do a faster gauss-jordan.
    """
    # parse and also find all vars
    var_set = set()
    for line in lines:
        line_split = line.split(" ")
        point = line_split[0]
        if "at" in set(line_split):
            x, y = line_split[-1].split(",")
            var_set.add(point)
        if "between" in set(line_split):
            p1, p2 = line_split[-1], line_split[-3]
            var_set.add(p1)
            var_set.add(p2)
            var_set.add(point)
        if "from" in set(line_split):
            p1, coord = line_split[-1], line_split[-3]
            var_set.add(point)
            var_set.add(p1)
    vars = list(var_set) # index of var -> index in augmented matrix
    # build the augmented matrix
    nvars, nrows = len(vars), len(lines)
    matrix = [[0 for _ in range(nvars+2)] for _ in range(nrows)] # add 2 cols for 2 coordinate dimensions in the aug matrix
    for i, line in enumerate(lines):
            line_split = line.split(" ")
            point = line_split[0]
            p_index = vars.index(point)
            if "at" in set(line_split):
                x, y = line_split[-1].split(",")
                # p = x,y
                matrix[i][p_index] = Fraction(1)
                matrix[i][-2] = Fraction(int(x))
                matrix[i][-1] = Fraction(int(y))
            if "between" in set(line_split):
                p1, p2 = line_split[-1], line_split[-3] # 2p - p1 - p2 = 0,0
                p1_index, p2_index = vars.index(p1), vars.index(p2)
                matrix[i][p_index] = Fraction(2)
                matrix[i][p1_index] = Fraction(-1)
                matrix[i][p2_index] = Fraction(-1)
                matrix[i][-2] = Fraction(0)
                matrix[i][-1] = Fraction(0)
            if "from" in set(line_split):
                p1, coord = line_split[-1], line_split[-3]
                x, y = coord.split(",")
                p1_index = vars.index(p1)
                # p - p1 = x,y
                matrix[i][p_index] = Fraction(1)
                matrix[i][p1_index] = Fraction(-1)
                matrix[i][-2] = Fraction(int(x))
                matrix[i][-1] = Fraction(int(y))
    # gauss-jordan elimination
    R, C = len(matrix), len(matrix[0])
    print(R, C, nvars) # note we have 791 equations, 887 vars -> might not have unique solution for all vars but lets see
    # recap gauss-jordan:
    # 1. for each col
    # 2. we find a pivot (if exists), swap to pivot row
    # 3. scale pivot to 1 (whole line scales accordingly)
    # 4. zero out all other rows above and below it for that col -- [note: ABOVE as well so any stray nums above is zeroed out]
    # 5. increment pivot row [so that everything above and left is zeroed out
    pivot_row = 0
    for c in range(C-2):
        print("col:", c, "/887")
        # find pivot from pivot row and below
        pivot_found = False
        for r in range(pivot_row, R):
            if matrix[r][c] != 0:
                matrix[pivot_row], matrix[r] = matrix[r], matrix[pivot_row]
                pivot_found = True
                break # stop immediately, dont go swap other rows
        if pivot_found:
            # scale pivot to 1
            scale = matrix[pivot_row][c]
            matrix[pivot_row] = [matrix[pivot_row][x]/scale for x in range(C)] # whole row divide by scale
            # zero out all other rows above and below
            for r in range(R):
                if r == pivot_row:
                    continue
                scale_at_r = matrix[r][c]
                # row = row - scale * pivot_row
                for cc in range(C):
                    matrix[r][cc] -= scale_at_r * matrix[pivot_row][cc]
            pivot_row += 1
    index_X = vars.index("X")
    for r in range(R):
        if matrix[r][index_X]  == 1:
            print(matrix[r])
            return (int(matrix[r][-2]), int(matrix[r][-1]))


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
