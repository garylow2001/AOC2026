import sys
from pathlib import Path

import math
import heapq


def parse_rooms(lines: list[str]):
    # pattern:
    # room (e.g. Room "R":) -> recursive -> mundane
    # keep parsing till the end
    i, n = 0, len(lines)
    rooms = {}
    while i < n:
        line = lines[i].strip()

        if not line:
            # skip over blank line
            i += 1
            continue

        # we should be on room now
        # Room "R":         -> split Room, split "" then take the middle
        if not line.startswith("Room"):
            raise Exception(f"invalid room {line}")

        name = line.split('"')[1]

        # got the room already, skip over empty lines
        i += 1
        while i < n and not lines[i].strip():
            i += 1

        # now we are at recursive
        recursive = []
        while i < n and lines[i].strip():
            recursive.append(lines[i].strip())
            i += 1

        # we ended on an empty line, so lets skip over empty lines again
        while i < n and not lines[i].strip():
            i += 1

        # now we are at mundane
        mundane = []
        while i < n and lines[i].strip():
            mundane.append(lines[i].strip())
            i += 1

        # allocate room to map
        rooms[name] = {
            "recursive": recursive,
            "mundane": mundane
        }

    return rooms

def part1(lines: list[str]):
    """
    initial thoughts (with abit of discussion with AI):
    obviously we cant just expand the map and do bfs from each entry point, we need a smarter way.
    we do not need to consider each .# point on the road in a room (T,t,9,2),
    we can just consider for each room, what are its connections (found by floodfill/bfs).
    For example maybe t we can enter from E(4,0) and exit S(5,1) and enter from N(0,3) and exit W(3,5)
    given this info when we stack rooms together we only can connect rooms that are adjacent
    where the exit of one is the entrance of another like W(4,5)->E(4,0) [WE connection relies on x being equal]
    
    From this we can expand out from expansion 0 (initial mundane room) all the way to expansion 8
    to find the connections from each entrance to each exit at room T expansion 8 by flood filling at each
    expansion 0 -> 8 using the (entrance,exit,dist) triplets for each room at each expansion

    Main algorithm would be to flood fill using all (expansion,room,entrance,exit,dist) -> (expansion+1,room,entrance,exit,dist)
    data structure uses
    expansions[(expansion, room)] : {
        (entrance_x, entrance_y): ((exit_x, exit_y, dist), (exit_x, exit_y, dist) ...)
        (entrance_x, entrance_y): ((exit_x, exit_y, dist), (exit_x, exit_y, dist) ...)
        ...
    }
    """
    rooms = parse_rooms(lines)
    print(rooms)
    expansions = {}
    # do an initial flood_fill/bfs on each room
    for room in rooms.keys():
        print(room)
        grid = [[char for char in line] for line in rooms[room]["mundane"]]
        R, C = len(grid), len(grid[0])
        entrances = []
        for r in range(R):
            for c in range(C):
                if r == 0 or r == R-1 or c == 0 or c == C-1:
                    if grid[r][c] == ".":
                        entrances.append((r,c))
        entrances_set = set(entrances)
        for ent_x, ent_y in entrances:
            # bfs/floodfill
            visited = set()
            q = []
            visited.add((ent_x, ent_y))
            q.append((ent_x, ent_y))
            steps = 0
            while q:
                new_q = []
                for cx, cy in q:
                    if (cx,cy) in entrances_set and (cx,cy) != (ent_x, ent_y):
                        # reach goal, add (entrance->exit) and (exit->entrance) to expansions
                        # entrance -> exit:
                        if (0,room) not in expansions:
                            expansions[(0,room)] = {}
                        if (ent_x, ent_y) not in expansions[(0,room)]:
                            expansions[(0,room)][(ent_x, ent_y)] = set()
                        expansions[(0,room)][(ent_x, ent_y)].add((cx,cy,steps))
                        # exit -> entrance:
                        if (cx, cy) not in expansions[(0,room)]:
                            expansions[(0,room)][(cx, cy)] = set()
                        expansions[(0,room)][(cx, cy)].add((ent_x,ent_y,steps))

                    for dx, dy in [[0,1],[0,-1],[1,0],[-1,0]]:
                        nx, ny = (cx+dx, cy+dy)
                        if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] == "." and (nx,ny) not in visited:
                            visited.add((nx,ny))
                            new_q.append((nx,ny))
                q = new_q
                steps += 1
    print(expansions)

    # All rooms same size: mundane m x m, recursive diagram s x s.
    first_room = next(iter(rooms.values()))
    m = len(first_room["mundane"])
    s = len(first_room["recursive"])

    # level_size[i] = side length of any block at level i
    # level 0 = mundane room (m), each composition multiplies side by s
    level_size = [m]
    for _ in range(1, 10):
        level_size.append(level_size[-1] * s)


    # now we expand out expansions from (exp0,room) for every room to (exp7,room) for every room to (exp8,room) for room T
    for i in range(1,10):
        child_L = level_size[i - 1]
        for room in rooms.keys():
            # find all entrances/exits -> find dist by bfsing:
            # start from each entrance (bigx,bigy,x,y):     (bigx,bigy) is the r,c of recursive of that room
            # find neighbours -> see if can connect NS, SN, WE, EW wise
            # if can connect add the dist up and store back into stack as (ent_bigx,ent_bigy,ent_x,ent_y,ex_bigx,ex_bigy,ex_x,ex_y,dist)
            # until we reach another entrance(exit) that is not the same entrance
            # then evaluate out the realx realy and store as (ent_x, ent_y): {(ex_x,ex_y,dist)} for that exp_room
            recursive_grid = [[r for r in rm] for rm in rooms[room]["recursive"]]
            print(recursive_grid)
            GR, GC = len(recursive_grid), len(recursive_grid[0])

            entrances = []
            seen = set()
            for r in range(GR):
                for c in range(GC):
                    # check expansions e.g. (0, 'T'): {(0, 2): {(2, 4, 4), (2, 0, 8), (4, 2, 6)}
                    child = recursive_grid[r][c]
                    if (i-1, child) not in expansions:
                        continue
                    child_expansions = expansions[(i-1, child)]

                    for rx, ry in child_expansions.keys():
                        candidate = None
                        if r == 0 and rx == 0:
                            candidate = (r, c, rx, ry)
                        elif r == GR-1 and rx == child_L - 1:
                            candidate = (r, c, rx, ry)
                        elif c == 0 and ry == 0:
                            candidate = (r, c, rx, ry)
                        elif c == GC-1 and ry == child_L - 1:
                            candidate = (r, c, rx, ry)

                        if candidate is not None and candidate not in seen:
                            seen.add(candidate)
                            entrances.append(candidate)
                            print(entrances)

            def flood_fill(entrances: list[set[int]]):
                # flood fill (using dijkstras to get shortest path) for each entrance in (i, room)
                # res shld be the dict of 
                # {
                # (entrance_x, entrance_y): ((exit_x, exit_y, dist), (exit_x, exit_y, dist) ...)
                # ...
                # }
                res = {} 
                for ibx, iby, isx, isy in entrances:
                    pq = []
                    best = {(ibx,iby,isx,isy):0}
                    heapq.heappush(pq, (0,ibx,iby,isx,isy))
                    while pq:
                        steps, bx, by, sx, sy = heapq.heappop(pq)
                        if steps != best.get((bx, by, sx, sy)):
                            # skip over shorter distances that we already evaluated
                            continue
                        curr_room = recursive_grid[bx][by]
                        # check neighbours to see if align entrance/exit
                        for dx, dy in [[0,1],[0,-1],[1,0],[-1,0]]:
                            nbx, nby = dx+bx, dy+by
                            # within bounds
                            if 0 <= nbx < GR and 0 <= nby < GC:
                                nei_room = recursive_grid[nbx][nby]
                                # early exit if room has no exit (from expansions)
                                if not (i-1, nei_room) in expansions:
                                    continue
                                # neighbour on top: nei south == curr north
                                for x,y in expansions[(i-1, curr_room)].keys(): # curr
                                    for comp_x, comp_y in expansions[(i-1, nei_room)].keys(): # nei
                                        curr_L = child_L
                                        nei_L = child_L
                                        cond1 = (dx,dy) == (-1,0) and x == 0 and comp_x == nei_L-1 and y == comp_y # neighbour on top: nei south == curr north
                                        cond2 = (dx,dy) == (1,0) and x == curr_L-1 and comp_x == 0 and y == comp_y # neighbour below: nei north == curr south
                                        cond3 = (dx,dy) == (0,-1) and y == 0 and comp_y == nei_L-1 and x == comp_x # neighbour on left: nei west == curr east
                                        cond4 = (dx,dy) == (0,1) and y == curr_L-1 and comp_y == 0 and x == comp_x # neighbour on right: nei east == curr west
                                        # calculate dist curr to nei and add up with steps (dist from ibx,iby,isx,isy)
                                        # curr_dist is dist from sx,sy to x,y
                                        # distance from current port (sx,sy) to crossing port (x,y) in same sub-block
                                        # e.g. if we are on eastern point of room X and want to go east to room Y, we pass through starting block.
                                        if (x, y) == (sx, sy):
                                            curr_dist = 0
                                        else:
                                            curr_dist = None
                                            for exit_x, exit_y, d in expansions[(i-1, curr_room)].get((sx, sy), ()):
                                                if (exit_x, exit_y) == (x, y):
                                                    curr_dist = d
                                                    break
                                            if curr_dist is None:
                                                continue

                                        if cond1 or cond2 or cond3 or cond4: # as long as they are connected
                                            base_dist = steps + curr_dist + 1
                                            # also make the crossing port itself a state in the neighbour
                                            if base_dist < best.get((nbx, nby, comp_x, comp_y), math.inf):
                                                best[(nbx, nby, comp_x, comp_y)] = base_dist
                                                heapq.heappush(pq, (base_dist, nbx, nby, comp_x, comp_y))
                                            # push the frontier: take all other exits with dist from nei
                                            for end_sx, end_sy, dist in expansions[(i-1, nei_room)][(comp_x,comp_y)]:
                                                total_dist = curr_dist + dist + steps + 1 # one more step to go from one room to the other
                                                if total_dist < best.get((nbx,nby,end_sx,end_sy), math.inf):
                                                    best[(nbx,nby,end_sx,end_sy)] = total_dist
                                                    heapq.heappush(pq, (total_dist,nbx,nby,end_sx,end_sy))
                        # check curr to see where else we could go in curr grid
                        for ex, ey, dist in expansions.get((i-1, curr_room), {}).get((sx, sy), ()):
                            td = steps + dist
                            if td < best.get((bx, by, ex, ey), math.inf):
                                best[(bx, by, ex, ey)] = td
                                heapq.heappush(pq, (td, bx, by, ex, ey))
                    
                    # at this point best connects (ibx,iby,isx,isy) from the entrance to all other points
                    # we should find other entrances that is not (ibx,iby,isx,isy) and they are exits and add them to res
                    set_entrances = set(entrances)
                    for point in best.keys():
                        if point in set_entrances and point != (ibx,iby,isx,isy):
                            # scale = level_size[i-1]
                            cbx, cby, csx, csy = point
                            dist = best[point]
                            scale = child_L
                            real_x = cbx * scale + csx
                            real_y = cby * scale + csy
                            real_ix = ibx * scale + isx
                            real_iy = iby * scale + isy
                            if (real_ix, real_iy) not in res:
                                res[(real_ix, real_iy)] = set()
                            res[(real_ix, real_iy)].add((real_x,real_y,dist))
                return res

            res = flood_fill(entrances)
            if res:
                expansions[(i,room)] = res

    target_side = level_size[9]
    summary = expansions[(9, "T")]
    # going from E to W
    return min(
        dist
        for (sx, sy), v in summary.items() if sy == 0
        for ex, ey, dist in v if ey == target_side - 1
    )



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
