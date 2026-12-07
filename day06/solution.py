"""Day 06 solution. Run: python solution.py [sample|input]"""

import sys
from pathlib import Path

import math


def part1(lines: list[str]):
    """
    thoughts:
    we can build an adj list
    corners = 2 neighbours, edges = 3 neighbours
    we can calculate the N=sidelength by just taking square root of the total number of elements
    then we can bfs N steps from each corner to find the potential middles
    intersection of all potential middles give us the true middle

    Note: i struggle with intersecting them all cleanly so i referred to:
    https://stackoverflow.com/questions/65184564/documentation-for-set-intersection-and-others
    """
    adj_list = dict()
    list_of_eles = set()
    for line in lines:
        to, from_str = line.split("-")
        from_list = from_str.split(",")
        # update total count
        list_of_eles.add(to)
        for from_ele in from_list:
            list_of_eles.add(from_ele)

        if to not in adj_list:
            adj_list[to] = from_list
        else:
            adj_list[to].extend(from_list)
        for from_ele in from_list:
            if from_ele not in adj_list:
                adj_list[from_ele] = [to]
            else:
                adj_list[from_ele].append(to)
    N = len(list_of_eles)
    sidelen = int(math.sqrt(N))
    len_to_middle = sidelen - 1 # from corner (x-1)/2 in one dir then (x-1)/2 in other dir = (x-1) total
    # print(len_to_middle)
    corners = set(x for x in adj_list.keys() if len(adj_list[x]) == 2)
    def bfs(point, steps):
        seen = set()
        seen.add(point)
        queue = [point]
        for i in range(steps):
            new_queue = []
            for curr in queue:
                for nei in adj_list[curr]:
                    if nei not in seen:
                        new_queue.append(nei)
                        seen.add(nei)
            queue = new_queue
        return set(queue)

    corner_to_res = {}
    for corner in corners:
        corner_to_res[corner] = bfs(corner, len_to_middle)
    set_res = set.intersection(*corner_to_res.values())
    return set_res

def part2(lines: list[str]):
    """
    The light with ID 1 goes at coordinates 47,30.
    The light with ID 2 goes at coordinates 29,59.
    The light with ID 3 goes at coordinates 56,35.
    thoughts:
    conventions: we have cartesian dist (like (29,59) -> (47,30)) as well as grid dist (1->2 is maybe 1 step in x 2 steps in y)
    we convert the dx,dy into actual cartesian changes in x and y 
    STRONG note: dx,dy in grid dist does not need to map cleanly to ^x,^y in cartesian
    in example dx = (1,0) and dy = (0,1)
    but it could be that dx = (1,3) and dy = (3,1) or something
    so we need 2 points to resolve this.
    1. Find grid dist between p1 and p2, and p1 and p3 ()
    2. Build the system of 2 equations and solve
    3. Find grid dist between p1

    How to find grid dist?
    we build out the grid coord by placing a corner arbitrarily as (0,0) and traverse the entire grid
    Invariant: FRONTIER always grows in x and y direction
    """
    # build adj list first
    adj_list = dict()
    for line in lines:
        to, from_str = line.split("-")
        from_list = from_str.split(",")
        if to not in adj_list:
            adj_list[to] = from_list
        else:
            adj_list[to].extend(from_list)
        for from_ele in from_list:
            if from_ele not in adj_list:
                adj_list[from_ele] = [to]
            else:
                adj_list[from_ele].append(to)
    print(adj_list)
    # fix a corner at (0,0)
    corners = [k for k in adj_list.keys() if len(adj_list[k]) == 2]
    print(corners)
    starting_corner = corners[0] # we fix 563 at (0,0)
    print(starting_corner)
    grid_mapping = dict()
    grid_mapping[starting_corner] = (0,0)
    seen = set()
    seen.add(starting_corner)
    queue = [starting_corner]
    while queue:
        new_queue = []
        # two passes:
        # 1. resolve intersections
        # 2. add new points
        # for both consider choice set and reduce it via seen
        for i1, light1 in enumerate(queue):
            for i2, light2 in enumerate(queue):
                if i1 != i2:
                    nei1 = set(adj_list[light1])
                    nei2 = set(adj_list[light2])
                    # intersection of 2 lightids neighbours can have 1 or 2 point
                    # we only take the one thats not seen
                    intersections = nei1.intersection(nei2)
                    new_intersection_ls = list(intersections.difference(seen))
                    if new_intersection_ls:
                        new_intersection = new_intersection_ls[0]
                        # print(new_intersection)
                        seen.add(new_intersection)
                        x1, y1 = grid_mapping[light1]
                        x2, y2 = grid_mapping[light2]
                        new_point = (max(x1,x2),max(y1,y2)) # apply invariant, frontier grows in x^,y^
                        grid_mapping[new_intersection] = new_point
                        new_queue.append(new_intersection)
                        # print(new_intersection, grid_mapping[new_intersection])
        # now we just add the new points in second pass
        for light in queue:
            for nei in adj_list[light]:
                if nei not in seen:
                    coord_seen = set(grid_mapping.values())
                    x,y = grid_mapping[light]
                    choices = [(x+1,y),(x,y+1)]
                    choice = [c for c in choices if c not in coord_seen][0]
                    # print("choice is:", choice)
                    seen.add(nei)
                    grid_mapping[nei] = choice
                    new_queue.append(nei)
        # print(new_queue)
        queue = new_queue
    # print(grid_mapping)
    # now we just need to do math
    # grid diff between id1 and id2 -> coord diff between id1 and id2
    # grid diff between id1 and id3 -> coord diff between id1 and id3
    id1_grid_coord = grid_mapping['1']
    id2_grid_coord = grid_mapping['2']
    id3_grid_coord = grid_mapping['3']
    id1_cartesian_coord = (47,30)
    id2_cartesian_coord = (29,59)
    id3_cartesian_coord = (56,35)
    grid_diff_12 = (id1_grid_coord[0] - id2_grid_coord[0], id1_grid_coord[1] - id2_grid_coord[1])
    cartesian_diff_12 = (id1_cartesian_coord[0] - id2_cartesian_coord[0], id1_cartesian_coord[1] - id2_cartesian_coord[1])
    print(grid_diff_12, cartesian_diff_12)
    grid_diff_13 = (id1_grid_coord[0] - id3_grid_coord[0], id1_grid_coord[1] - id3_grid_coord[1])
    cartesian_diff_13 = (id1_cartesian_coord[0] - id3_cartesian_coord[0], id1_cartesian_coord[1] - id3_cartesian_coord[1])
    print(grid_diff_13, cartesian_diff_13)
    # AT THIS POINT WE DO PURE MATH
    # From the 2 print statements:
    # 18x + 29y = (18, -29)
    # -9x + 5y = (-9, -5)
    # solving both: x=1, y=-1
    print(grid_mapping['2026']) # this produces (13,24)
    print(grid_mapping['1']) # this produces (27,36)
    # we know (27,36) maps to (47,30),
    # we can take the translation of point 2026 from point 1 in cartesian and add to (47,30)
    grid_diff_2026_1 = (grid_mapping['2026'][0] - grid_mapping['1'][0], grid_mapping['2026'][1] - grid_mapping['1'][1])
    cartesian_diff_2026_1 = (grid_diff_2026_1[0] * 1, grid_diff_2026_1[1] * -1)
    id2026_cartesian_coord = (id1_cartesian_coord[0] + cartesian_diff_2026_1[0], id1_cartesian_coord[1] + cartesian_diff_2026_1[1])
    return id2026_cartesian_coord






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
