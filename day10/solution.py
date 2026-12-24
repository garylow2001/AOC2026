import sys
from pathlib import Path
from collections import deque
import math
import heapq

def bfs(grid, robot, shelter):
    """returns number of steps for robot to shelter, inf if not reachable (fully blocked)"""
    R, C = len(grid), len(grid[0])
    q = deque()
    q.append(robot)
    visited = set()
    visited.add(robot)
    steps = 0
    while q:
        new_q = []
        for curr in q:
            if curr == shelter:
                return steps
            cr, cc = curr
            for dr, dc in [[-1, 0], [1, 0], [0, -1], [0, 1]]:
                nr, nc = cr+dr, cc+dc
                if nr >= 0 and nr < R and nc >= 0 and nc < C \
                    and (nr,nc) not in visited \
                    and grid[nr][nc] in (".","S"):
                    visited.add((nr,nc))
                    new_q.append((nr,nc))
        steps += 1
        q = new_q
    return math.inf # not reachable

def min_cost_assignment(m):
    """
    Follows the held-karp algorithm: https://rosettacode.org/wiki/Held%E2%80%93Karp_algorithm
    dp[mask] = min cost assigning the first popcount(mask) robots to `mask`
    """
    k, n = len(m), len(m[0])
    INF = float("inf")
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == INF:
            continue
        r = bin(mask).count("1")        # next robot to place
        if r >= k:
            continue
        for s in range(n):
            if mask & (1 << s):
                # shelter taken
                continue                
            nm = mask | (1 << s)
            c = dp[mask] + m[r][s]
            if c < dp[nm]:
                dp[nm] = c
    full = (1 << n) - 1
    return dp[full] if k == n else min(
        (dp[mask] for mask in range(1 << n) if bin(mask).count("1") == k),
        default=math.inf)

def find_optimal_cost(grid):
    # find all @ pos, find all S pos
    R, C = len(grid), len(grid[0])
    rpos = []
    spos = []
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "@":
                rpos.append((r,c))
            if grid[r][c] == "S":
                spos.append((r,c))
    m = [[0 for _ in spos] for _ in rpos]
    for idr, robot in enumerate(rpos):
        for ids, shelter in enumerate(spos):
            dist = bfs(grid, robot, shelter)
            m[idr][ids] = dist
    optimal_cost = min_cost_assignment(m)
    print(optimal_cost)
    return optimal_cost

    

    

def part1(lines: list[str]):
    """
    initial thoughts:
    i just bfs to find the shortest path from each @ to each S and record it in a 2d matrix m[@][S] = x
    find the min cost in that 2d matrix across the @, S assignment pairs

    first blocker:
    i tried to find the min cost by going through each permutation of assignment and finding the costs,
    this stalls in 2nd grid of input as it has 12 @ 12 S assignment pairs.
    instead we need to use held-karp https://rosettacode.org/wiki/Held%E2%80%93Karp_algorithm to solve it fast.
    """
    grids = [[char for char in line] for line in lines]
    grid1 = grids[:9]
    grid2 = grids[10:17]
    grid3 = grids[18:27]
    grid4 = grids[28:45]
    grid5 = grids[46:]
    test_grid1 = grids[:7]
    test_grid2 = grids[8:15]
    test_grid3 = grids[16:]

    if test:
        op1 = find_optimal_cost(test_grid1)
        op2 = find_optimal_cost(test_grid2)
        op3 = find_optimal_cost(test_grid3)
        print(op1,op2,op3)
        res = op1*op2*op3
        print(res)
        return res

    
    op1 = find_optimal_cost(grid1)
    op2 = find_optimal_cost(grid2)
    op3 = find_optimal_cost(grid3)
    op4 = find_optimal_cost(grid4)
    op5 = find_optimal_cost(grid5)
    print(op1,op2,op3,op4,op5)
    res = op1*op2*op3*op4*op5
    print(res)
    return res


def serialize(list_of_robots: list):
    # sort first, serialize into strings
    # e.g. [(0,1), (0,2), (0,3)] -> "0;1;0;2;0;3"
    list_of_robots.sort(key=lambda x: x[0])
    list_of_robots.sort(key=lambda x: x[1])
    res = ";".join(str(num) for pair in list_of_robots for num in pair)
    # print(res)
    return res

def deserialize(robot_str: str):
    # "0;1;0;2;0;3" -> [(0,1), (0,2), (0,3)]
    split_str = robot_str.split(";")
    # print(split_str)
    res = [(int(split_str[i]),int(split_str[i+1])) for i in range(0, len(split_str), 2)]
    # print(res)
    return res

def has_reached_goal(list_of_robot_pos, spos):
    return set(list_of_robot_pos) <= set(spos)

def a_star_search(grid):
    """
    f = h(s) + g(s)
    g = g(s)
    serialized = current serialized state of robots positions
    """
    R, C = len(grid), len(grid[0])
    rpos = []
    spos = []
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "@":
                rpos.append((r,c))
            if grid[r][c] == "S":
                spos.append((r,c))
    initial_pos = rpos
    initial_pos_serialized = serialize(initial_pos)

    dist = [[math.inf for _ in range(C)] for _ in range(R)]
    # precompute dist matrix: shortest dist for each position to nearest shelter
    q = deque() # start with all the shelters
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "S":
                dist[r][c] = 0
                q.append((r,c))
    # use bfs
    while q:
        cr, cc = q.popleft()
        for dr, dc in [(-1,0), (1,0), (0, -1), (0,1)]:
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < R and 0 <= nc < C \
                and grid[nr][nc] in (".","S","@"):
                new_dist = dist[cr][cc] + 1 # new dist for (nr, nc)
                if new_dist < dist[nr][nc]:
                    dist[nr][nc] = new_dist
                    q.append((nr, nc))
    print(dist)

    def h(robot_positions: list):
        return max(dist[r][c] for r,c in robot_positions)
    
    g_score = {initial_pos_serialized: 0}
    pq = [(h(initial_pos)+0, 0 , initial_pos_serialized)] # f, g, serialized
    steps = 0
    while pq:
        f, g, curr_serialized = heapq.heappop(pq)
        if g != g_score.get(curr_serialized):
            print("stale entry: shouldnt happen")
            continue # stale entry

        curr = deserialize(curr_serialized)
        if has_reached_goal(curr, spos):
            return g
        
        for dr, dc in [[-1, 0], [1, 0], [0, -1], [0, 1]]:
            next_robots_pos = []
            # get the next position for all robots after executing move
            for robot_pos in curr:
                cr, cc = robot_pos
                nr, nc = cr+dr, cc+dc
                if nr >= 0 and nr < R and nc >= 0 and nc < C \
                    and (nr,nc) not in curr \
                    and grid[nr][nc] in (".","S","@"):
                    next_robots_pos.append((nr,nc))
                else:
                    next_robots_pos.append((cr,cc))
            # print("next", next_robots_pos)
            serialized_next_robot_pos = serialize(next_robots_pos)
            new_g = g + 1
            if new_g < g_score.get(serialized_next_robot_pos, math.inf):
                g_score[serialized_next_robot_pos] = new_g
                heapq.heappush(pq, (new_g + h(next_robots_pos), new_g, serialized_next_robot_pos))

    return math.inf



def part2(lines: list[str]):
    """
    initial thoughts:
    we just bfs through the grid with each step.
    visited set would have to store the r number of robots' positions like ((1,1),(1,5),(1,8),(1,10))
    we start from initial robot position, and bfs to find the solution, incrementing step each time (our stack/queue may blow up...)
    at each step of the bfs:
        for each all robot position in stack:
            we check if we are at the goal state (each robot position is a shelter position) [this can be a subset check]
            we add the position to visited
            we consider for each direction L R U D:
            calculate the next position for each robot (one small note is that no need check OB because bounded by # walls)
            add to queue/stack
        increment step

    additional note:
    - in calculating next pos: if invalid robot pos (blocked by robot/wall etc), robot stays put on next move
    - robot can move into a initial robot pos (@) now
    - robots must not move into same tile at same time (first robot that gets that tile wins)

    After running BFS i realise its too slow for grid 2.
    We need to add another heuristic -> max dist from robot to nearest shelter
    heuristic MUST be less than goal, f(s) = g(s) + h(s), h(s) < g(s) so that it is admissible
    admissibile + consistent = optimal
    then we can convert bfs to a* search
    One trick is to precompute distances for each coord to the nearest shelter then we can j lookup the 2d matrix
    """
    grids = [[char for char in line] for line in lines]
    grid1 = grids[:9]
    grid2 = grids[10:17]
    grid3 = grids[18:27]
    grid4 = grids[28:45]
    grid5 = grids[46:]
    test_grid1 = grids[:7]
    test_grid2 = grids[8:15]
    test_grid3 = grids[16:]

    if test:
        op1 = a_star_search(test_grid1)
        op2 = a_star_search(test_grid2)
        op3 = a_star_search(test_grid3)
        print(op1,op2,op3)
        res = op1*op2*op3
        print(res)
        return res
    else:
        op1 = a_star_search(grid1)
        print("op1", op1)
        op3 = a_star_search(grid3)
        print("op3", op3)
        op4 = a_star_search(grid4)
        print("op4", op4)
        op5 = a_star_search(grid5)
        print("op5", op5)
        op2 = a_star_search(grid2)
        print("op2", op2)
        print(op1,op2,op3,op4,op5)
        res = op1*op2*op3*op4*op5
        print(res)
        return res


def main() -> None:
    global test
    mode = sys.argv[1] if len(sys.argv) > 1 else "input"
    path = Path(__file__).parent / ("sample.txt" if mode.startswith("s") else "input.txt")
    test = mode.startswith("s")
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
