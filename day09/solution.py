import sys
from pathlib import Path
from copy import deepcopy
def propagate(grid:  list[list[set[str]]]):
    R, C = len(grid), len(grid[0])
    # print(grid)
    stop = False
    while not stop:
        num_reduced = 0 # used to determine if break
        for r in range(R):
            for c in range(C):
                before_len = len(grid[r][c])
                neighbours = [[r,c-1],[r,c+1],[r+1,c],[r-1,c]] #left, right, up, down
                # main checks
                for i, nei in enumerate(neighbours):
                    nei_r, nei_c = nei
                    # left
                    if i == 0:
                        # OB block check
                        left_blocked = False
                        left_open = False
                        # ob block check
                        if nei_r < 0 or nei_r >= R or nei_c < 0 or nei_c >= C:
                            left_blocked = True
                        # left block check
                        elif grid[nei_r][nei_c] <= {"#","|","J","7"}:
                            left_blocked = True
                        # left open check
                        elif grid[nei_r][nei_c] <= {"-","F","L"}:
                            left_open = True
                        if left_blocked:
                            grid[r][c] -= {"-","J","7"}
                        if left_open:
                            grid[r][c] -= {"|","F","L"}

                    # right
                    if i == 1:
                        # OB block check
                        right_blocked = False
                        right_open = False
                        # ob block check
                        if nei_r < 0 or nei_r >= R or nei_c < 0 or nei_c >= C:
                            right_blocked = True
                        # right block check
                        elif grid[nei_r][nei_c] <= {"#","|","L","F"}:
                            right_blocked = True
                        # right open check
                        elif grid[nei_r][nei_c] <= {"-","7","J"}:
                            right_open = True
                        if right_blocked:
                            grid[r][c] -= {"-","F","L"}
                        if right_open:
                            grid[r][c] -= {"|","J","7"}

                    # up
                    if i == 3:
                        # OB block check
                        up_blocked = False
                        up_open = False
                        # ob block check
                        if nei_r < 0 or nei_r >= R or nei_c < 0 or nei_c >= C:
                            up_blocked = True
                        # up block check
                        elif grid[nei_r][nei_c] <= {"#","-","L","J"}:
                            up_blocked = True
                        # up open check
                        elif grid[nei_r][nei_c] <= {"|","F","7"}:
                            up_open = True
                        if up_blocked:
                            grid[r][c] -= {"|","J","L"}
                        if up_open:
                            grid[r][c] -= {"-","F","7"}

                    # down
                    if i == 2:
                        # OB block check
                        down_blocked = False
                        down_open = False
                        # ob block check
                        if nei_r < 0 or nei_r >= R or nei_c < 0 or nei_c >= C:
                            down_blocked = True
                        # down block check
                        elif grid[nei_r][nei_c] <= {"#","-","7","F"}:
                            down_blocked = True
                        # down open check
                        elif grid[nei_r][nei_c] <= {"|","L","J"}:
                            down_open = True
                        if down_blocked:
                            grid[r][c] -= {"|","F","7"}
                        if down_open:
                            grid[r][c] -= {"-","J","L"}

                    after_len = len(grid[r][c])
                    if after_len == 0:
                        print("impossible arrangement detected -- propagate terminating early")
                        return grid
                    if before_len != after_len:
                        num_reduced += 1

        # print(grid)
        if num_reduced == 0:
            stop = True

    return grid


def part1(lines: list[str]):
    """
    thoughts:
    we start by making a 3d grid of r x c x possibilities of the item at that position.
    all "." has possibilities {"|","-","L","J","7","F"}.
    this will get further reduced as we go along and checking the 4 neighbours (up down left right).
    We can reduce the set of possibilities if we know one neighbour blocks off one side (if top is blocked we can - {"|","J","L})
    interjection here: we can also reduce the set of possibilities if we know one neighbour OPENS up to it 
    e.g. if top is open, we cannot place {"-","F","7"}
    We keep reducing the possibilities, keeping track of the num reductions as a way to terminate the while loop.
    O(n^3)
    """
    grid = [[{"|","-","L","J","7","F"} if char == "." else {char} for char in line] for line in lines]
    R, C = len(grid), len(grid[0])
    print(grid)
    grid = propagate(grid)
    # look through again and do the math
    res = 0
    cost_map = {"|":2,"-":3,"F":5,"7":7,"L":11,"J":13}
    for r in range(R):
        for c in range(C):
            if len(grid[r][c]) == 1:
                (ch,) = grid[r][c] # tuple unpacking
                if ch in {"|","-","F","7","L","J"}:
                    position_factor = 1 + r + c*1000
                    res += position_factor * cost_map[ch]
    return res


def check_impossible(grid:  list[list[set[str]]]):
    R, C = len(grid), len(grid[0])
    for r in range(R):
        for c in range(C):
            if len(grid[r][c]) == 0:
                return True
    return False

def check_completed(grid:  list[list[set[str]]]):
    R, C = len(grid), len(grid[0])
    for r in range(R):
        for c in range(C):
            if len(grid[r][c]) != 1:
                return False
    # pick arbitrary starting point
    starting_point = (0,0)
    for r in range(R):
        for c in range(C):
            if len(grid[r][c]) == 1:
                (ch,) = grid[r][c]
                if ch != "#":
                    starting_point = (r,c)
                    break
    # dfs walk from starting 
    return check_loop(grid,starting_point)

def check_loop(grid:  list[list[set[str]]], starting_point: set[str,str]):
    # we assume this is called after no empty set and no len > 1 cell
    direction_mapping = {
       "|": {(-1,0), (1,0)},   # up, down
       "-": {(0,-1), (0,1)},   # left, right
       "F": {(1,0), (0,1)},    # down, right
       "7": {(1,0), (0,-1)},   # down, left
       "L": {(-1,0), (0,1)},   # up, right
       "J": {(-1,0), (0,-1)},  # up, left
    }
    prev, curr = None, starting_point
    steps = 0
    # find total non-hashed cells
    total_non_hash = 0
    R, C = len(grid), len(grid[0])
    for r in range(R):
        for c in range(C):
            if len(grid[r][c]) == 1:
                (ch,) = grid[r][c]
                if ch != "#":
                    total_non_hash += 1
    while True:
        if steps > total_non_hash:
            # wandered off loop
            return False
        r, c = curr
        if len(grid[r][c]) == 1:
            (ch,) = grid[r][c]
            if ch not in direction_mapping:
                return False
            dir1, dir2 = direction_mapping[ch]
            next1, next2 = (r+dir1[0], c+dir1[1]), (r+dir2[0], c+dir2[1])
            next_point = next1 if next1 != prev else next2
            steps += 1
            prev, curr = curr, next_point
            # stop when back to start
            if curr == starting_point:
                break
    return steps == total_non_hash

def check_premature_loop(grid:  list[list[set[str]]]):
    """mainly copied from check_completed and check_loop
    how it works:
    cycle closes while there are ambiguous (len > 1) tiles, so count < total non-hash cells
    if count == total non-hash, it is a single close loop, which will be detected as completed later on
    """
    R, C = len(grid), len(grid[0])
    direction_mapping = {
        "|": {(-1,0), (1,0)},   # up, down
        "-": {(0,-1), (0,1)},   # left, right
        "F": {(1,0), (0,1)},    # down, right
        "7": {(1,0), (0,-1)},   # down, left
        "L": {(-1,0), (0,1)},   # up, right
        "J": {(-1,0), (0,-1)},  # up, left
    }
    # find total non-hashed cells
    total_non_hash = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] != {"#"}:
                total_non_hash += 1
    visited = set()
    for r in range(R):
        for c in range(C):
            starting_point = (r,c)
            if starting_point in visited or len(grid[r][c]) != 1 or grid[r][c] == {"#"}:
                continue
            seen = set()
            prev, curr = None, starting_point
            steps = 0
            while True:
                seen.add(curr)
                r, c = curr
                (ch,) = grid[r][c]
                dir1, dir2 = direction_mapping[ch]
                next1, next2 = (r+dir1[0], c+dir1[1]), (r+dir2[0], c+dir2[1])
                next_point = next1 if next1 != prev else next2
                steps += 1
                if next_point == starting_point:
                    if steps < total_non_hash:
                        return True
                    else:
                        break # single loop -> will get caught as completed later on
                
                # check validity of next point
                nr, nc = next_point
                if nr >= R or nr < 0 or nc >= C or nc < 0:
                    return False
                # run into ambiguous cell -> cant tell if premature loop
                if len(grid[nr][nc]) != 1:
                    break
                if grid[nr][nc] == {"#"}:
                    return False
                if prev is not None and prev not in (next1, next2):
                    # grid is broken -> should have been caught by check_impossible
                    return False
                visited.add(curr)
                prev, curr = curr, next_point
            visited |= seen
    return False

def part2(lines: list[str]):
    """
    initial thoughts which were wrong:
    - we can start off from part1's result grid.
    - we need to consider every still open-to-possibilities cell (len(grid[r][c]) > 1) and we have that many choices to make
    - what we could do is we start from most constrained cell:
        - pick one option and then propagate the other cells until either: we reach an end state, or impossible state
        - how to check if impossible state/end state? (to be answered)
        - this would involve dfs with search space (r,c,possibility)
    - we can refactor part1's logic to "propagate" out from one constrained cell
    so lets say at [0,0] we have {"F","J"} then we choose "F" for [0,0] we can propagate out until 3 conds:
    1. we finish -> return 
    2. we hit impossible state -> return and try "J"
    3. we hit intermediate state -> continue backtrack by checking most constrained cell and choosing another option

    Here is where we employ wishful thinking. throw ourself into a random iteration in this backtracking algo:
    we are in an unfinished grid state, we choose an ambiguous cell that has lets say 3 options.
    we choose 1 option, we backtrack down this choice -> we ASSUME backtrack will give us an answer either solved/fail
    if solved we can know that this option works and backtrack will give us the solved=True + the final grid which we can return.
    if option 1 fails, then we can just try option 2 and option 3, and since the grid MUST have a solved solution, one of them will
    return us the correct answer!

    things to add:
    1. we can check for completion by checking (1) all cells len(possibilities)==1, (2) we can dfs walk from any cell to reach all cells
    2. we can check for impossible if there are any empty cells.
    Empty cells can happen during the propagation and when empty cell occurs, its neighbours view it as both blocked and open
    since empty set is a subset of every other set.
    so we must terminate early when doing propagate.

    further note:
    after implementing the propagate and backtrack algorithm with the check_impossible and check_completed, the program doesnt terminate.
    this is because it ran into a closed loop within the grid itself. we need to be able to detect the smaller closed loop and exit early.

    OVERHAUL:
    instead of picking an arbitrary constrained cell -> we pick one cell -> backtrack through its neighbours only.
    """
    # need to extend recursion depth for this qn
    sys.setrecursionlimit(100_000)
    # copy from part 1
    direction_mapping = {
        "|": {(-1,0), (1,0)},   # up, down
        "-": {(0,-1), (0,1)},   # left, right
        "F": {(1,0), (0,1)},    # down, right
        "7": {(1,0), (0,-1)},   # down, left
        "L": {(-1,0), (0,1)},   # up, right
        "J": {(-1,0), (0,-1)},  # up, left
    }
    grid = [[{"|","-","L","J","7","F"} if char == "." else {char} for char in line] for line in lines]
    grid = propagate(grid)
    R, C = len(grid), len(grid[0])
    total_non_hash = sum(1 for r in range(R) for c in range(C) if grid[r][c] !={"#"})
    start = None
    for r in range(R):
        for c in range(C):
            if grid[r][c] != {"#"}:
                start = (r,c)
                break
    if start is None:
        return False # shouldnt happen

    visited = set()

    stats = {"nodes": 0, "max_road": 0, "backtracks": 0}

    def backtrack(prev, curr):
        """returns completed T/F/None and current grid state.
        From a given point: 
        check if we are back to start point -> if it is check if we touched total number of non-# tiles
        if yes -> completed and we return True with the grid, if no -> non-single closed grid so False
        1. if it is len == 1 and valid -> continue walk by choosing next cell that is not prev cell
        (we must also check that the cell opens back to prev cell)
        2. if it is ambiguous (len > 1):
        pick 1, set the grid state to that continue walk and check if completed or not, if completed we return True with the grid
        else we pick another option and do the same check until all options exhausted.
        In this case we also check for (1) out of bounds (2) # (3) len == 0 before the next walk
        by maintaining this invariant we do not need to check for these 3 conditions at the start and can assume that the cell we
        are focusing on at the start of the walk is a valid cell of length 1 OR an ambiguous cell
        """
        # assume curr is walkable or ambiguous cell (multiple options)
        stats["nodes"] += 1
        stats["max_road"] = max(stats["max_road"], len(visited))
        if stats["nodes"] % 10_000 == 0:
            print(f"[progress] nodes={stats['nodes']} road_len={len(visited)} "
                  f"max_road={stats['max_road']} backtracks={stats['backtracks']}")
        if curr == start:
            return len(visited) == total_non_hash
        if curr in visited:
            return False # ended up on an already touched cell
        cr, cc = curr
        # ----- early prune ------
        # check the other 3 neighbours (that dont connect to prev) to see if:
        # they are ambiguous, force-open (this cell must open to it), or force-close (this cell must not open to it)
        # if force-open > 1 or force-open + ambiguous < 1 we can prune as impossible to continue
        force_open, force_close, ambiguous = 0, 0, 0
        for i, (dr, dc) in enumerate([[-1,0],[1,0],[0,-1],[0,1]]): # up, down, left, right
            is_up, is_down, is_left, is_right = 0, 1, 2, 3
            open_down = {"|","F","7"}
            open_up = {"|","J","L"}
            open_left = {"-","J","7"}
            open_right = {"-","F","L"}
            nr, nc = cr + dr, cc + dc
            if prev == (nr,nc):
                continue
            # force close = OB, empty, # 
            if nr < 0 or nr >= R or nc < 0 or nc >= C or len(grid[nr][nc]) == 0 or grid[nr][nc] == {"#"}:
                force_close += 1
                continue
            nxt_node = grid[nr][nc]
            # force close = decided neighbour or #
            if nxt_node == {"#"}:
                force_close += 1
                continue
            if len(nxt_node) == 1:
                if (i == is_left and not nxt_node <= open_right) or (i == is_right and not nxt_node <= open_left) \
                    or (i == is_up and not nxt_node <= open_down) or (i == is_down and not nxt_node <= open_up):
                    force_close += 1
                    continue
            # force open checks
            if i == is_right and nxt_node <= open_left:
                force_open += 1
            elif i == is_left and nxt_node <= open_right:
                force_open += 1
            elif i == is_up and nxt_node <= open_down:
                force_open += 1
            elif i == is_down and nxt_node <= open_up:
                force_open += 1
            else:
                ambiguous += 1
        if force_open > 1 or (force_open + ambiguous) < 1:
            return False
        # ---------------------
        visited.add(curr)

        if len(grid[cr][cc]) == 1:
            (ch,) = grid[cr][cc]
            if ch not in direction_mapping:
                print("curr not in direction mapping -- shouldnt be possible")
                visited.discard(curr)
                return False
            dir1, dir2 = direction_mapping[ch]
            nxt1 = (cr+dir1[0],cc+dir1[1])
            nxt2 = (cr+dir2[0],cc+dir2[1])
            if prev not in (nxt1, nxt2):
                print("impossible state -- next two cells dont link back to prev")
                visited.discard(curr)
                return False
            nxt = nxt1 if prev == nxt2 else nxt2
            result =  backtrack(curr, nxt) # prev -> curr, curr -> nxt
            visited.discard(curr)
            return result
        else:
            # ambiguous state, multiple choices
            for choice in list(grid[cr][cc]):
                dir1, dir2 = direction_mapping[choice]
                nxt1 = (cr+dir1[0],cc+dir1[1])
                nxt2 = (cr+dir2[0],cc+dir2[1])
                if prev not in (nxt1, nxt2):
                    continue # doesnt link back so not valid choice -> go next choice
                nxt = nxt1 if prev == nxt2 else nxt2
                n1, n2 = nxt
                # check validity of next if follow choice
                if n1 < 0 or n1 >= R or n2 < 0 or n2 >= C:
                    continue # OB
                if len(grid[n1][n2]) == 0:
                    continue
                if len(grid[n1][n2]) == 1 and grid[n1][n2] == {"#"}:
                    continue
                # valid next cell: (1) walkable or (2) ambiguous [multiple choices]
                # set grid -> backtrack -> unset
                prev_cell = grid[cr][cc] # save to restore later
                grid[cr][cc] = {choice}
                if backtrack(curr, nxt):
                    return True
                stats["backtracks"] += 1
                grid[cr][cc] = prev_cell # restore if backtracking doesnt produce completed state
            # at this point all choices exhausted and still we do not get completed state
            visited.discard(curr)
            return False
        
    # start from first cell
    visited.add(start)
    for choice in list(grid[start[0]][start[1]]):
        saved = set(grid[start[0]][start[1]])
        grid[start[0]][start[1]] = {choice}
        dir1, _ = direction_mapping[choice]
        nxt = (start[0] + dir1[0], start[1] + dir1[1]) # we just take 1 direction
        if backtrack(start,nxt):
            print(grid)
            return True
        grid[start[0]][start[1]] = saved
    return None


        
            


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
