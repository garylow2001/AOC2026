Model: every shared boundary between two tiles is an EDGE with three states:
    True  (ON)  — the trace definitely crosses this boundary
    False (OFF) — the trace definitely does not
    None (UNKNOWN)

Two flat arrays store the shared edges:
    v[k][c] — edge between (k-1,c) and (k,c), k in 0..R      (vertical walls)
    h[r][k] — edge between (r,k-1) and (r,k), k in 0..C      (horizontal walls)

Every non-# tile connects in exactly TWO directions, so per tile:
    exactly 2 ON edges and 2 OFF edges (once decided).

Propagation rules (worklist-driven):
    R1: 2 ON edges   -> all remaining edges OFF
    R2: 2 OFF edges  -> all remaining edges ON
    R3: ON + UNKNOWN < 2 -> contradiction (starved)

Global rule (part 2 only), enforced with union-find:
    R4: an UNKNOWN edge whose two tiles are already in the same connected
        component would seal a premature sub-loop -> it must be OFF.
        (Exception: if the component already contains every trace tile, the
         edge may be the final closure.)

Part 1: propagate (R1-R3) to fixpoint, sum decided tiles.
Part 2: propagate + R4 (+ tiny search if anything stays unknown),
        then sum the fully-repaired board.
"""

import sys
from pathlib import Path
from collections import deque

ON, OFF, UNKNOWN = True, False, None

OPEN_DIRS = {                       # shape -> its two connection directions
    "|": ((-1, 0), (1, 0)),
    "-": ((0, -1), (0, 1)),
    "F": ((1, 0), (0, 1)),
    "7": ((1, 0), (0, -1)),
    "L": ((-1, 0), (0, 1)),
    "J": ((-1, 0), (0, -1)),
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


class Contradiction(Exception):
    pass


def uf_init(board, a, b):
    C = board.C
    closed = board._uf.union(a[0] * C + a[1], b[0] * C + b[1])
    if closed and board._uf.comp_size(a[0] * C + a[1]) != board.total:
        raise Contradiction("clue edges form a premature sub-loop")


class EdgeBoard:
    def __init__(self, lines):
        self.R = len(lines)
        self.C = len(lines[0])
        self.tile = [list(row) for row in lines]
        # vertical walls: v[k][c] between (k-1,c) and (k,c); horizontal: h[r][k]
        self.v = [[UNKNOWN] * self.C for _ in range(self.R + 1)]
        self.h = [[UNKNOWN] * (self.C + 1) for _ in range(self.R)]
        self.total = sum(1 for r in range(self.R) for c in range(self.C)
                         if self.tile[r][c] != "#")
        self.trail = []                      # undo log for the search
        self._uf = UnionFind(self.R * self.C, self.total)
        self._init_edges()

    # ---- edge helpers -------------------------------------------------
    def _init_edges(self):
        R, C, v, h, tile = self.R, self.C, self.v, self.h, self.tile
        # board border is always OFF
        for c in range(C):
            v[0][c] = OFF
            v[R][c] = OFF
        for r in range(R):
            h[r][0] = OFF
            h[r][C] = OFF
        # walls: every edge touching a # is OFF
        for r in range(R):
            for c in range(C):
                if tile[r][c] == "#":
                    v[r][c] = OFF
                    v[r + 1][c] = OFF
                    h[r][c] = OFF
                    h[r][c + 1] = OFF
        # clue tiles: fix their four edges
        for r in range(R):
            for c in range(C):
                ch = tile[r][c]
                if ch in OPEN_DIRS:
                    dirs = set(OPEN_DIRS[ch])
                    for (dr, dc) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        val = (dr, dc) in dirs
                        if (dr, dc) == (-1, 0):
                            self._set("v", r, c, val, union=False, log=False)
                        elif (dr, dc) == (1, 0):
                            self._set("v", r + 1, c, val, union=False, log=False)
                        elif (dr, dc) == (0, -1):
                            self._set("h", r, c, val, union=False, log=False)
                        else:
                            self._set("h", r, c + 1, val, union=False, log=False)
        # union every initial ON edge so connectivity starts correct
        for k in range(1, self.R):
            for c in range(self.C):
                if self.v[k][c] is ON:
                    uf_init(self, (k - 1, c), (k, c))
        for r in range(self.R):
            for k in range(1, self.C):
                if self.h[r][k] is ON:
                    uf_init(self, (r, k - 1), (r, k))

    def get_edge(self, kind, r, c):
        """Edge value; out-of-bounds reads as OFF (board border)."""
        if kind == "v":
            if r < 0 or r > self.R:
                return OFF
            return self.v[r][c]
        if c < 0 or c > self.C:
            return OFF
        return self.h[r][c]

    def _set(self, kind, r, c, val, union, log, uf=None):
        """Set edge (kind,r,c)=val; returns (changed?, loop_closed?)."""
        cur = self.get_edge(kind, r, c)
        if cur is val or cur is not None:
            return (False, False)
        if log:
            self.trail.append(("e", kind, r, c))
        if kind == "v":
            self.v[r][c] = val
        else:
            self.h[r][c] = val
        if val is ON and union and uf is not None:
            a, b = self._adjacent(kind, r, c)
            closed = uf.union(a[0] * self.C + a[1], b[0] * self.C + b[1])
            return (True, closed)
        return (True, False)

    def _adjacent(self, kind, r, c):
        if kind == "v":
            return ((r - 1, c), (r, c))
        return ((r, c - 1), (r, c))


class UnionFind:
    def __init__(self, n, total):
        self.parent = list(range(n))
        self.size = [1] * n
        self.total = total
        self.trail = []

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        """Returns True if a and b were ALREADY connected (cycle closure)."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return True
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.trail.append((rb, self.parent[rb], ra, self.size[ra]))
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return False

    def comp_size(self, x):
        return self.size[self.find(x)]


def propagate(board: EdgeBoard, uf: UnionFind | None, allow_subloop_rule: bool):
    board._uf = uf
    """Worklist propagation to fixpoint. Returns False on contradiction."""
    R, C = board.R, board.C
    work = deque((r, c) for r in range(R) for c in range(C))
    inq = set(work)
    while True:
        while work:
            r, c = work.popleft()
            inq.discard((r, c))
            ch = board.tile[r][c]
            if ch == "#":
                continue
            edges = [("v", r, c), ("v", r + 1, c), ("h", r, c), ("h", r, c + 1)]
            vals = [board.get_edge(k, rr, cc) for (k, rr, cc) in edges]
            ons = sum(1 for x in vals if x is ON)
            offs = sum(1 for x in vals if x is OFF)
            if ons > 2 or offs > 2:
                raise Contradiction(f"tile ({r},{c}) has {ons} ON / {offs} OFF")
            if ons + (len(vals) - ons - offs) < 2:
                raise Contradiction(f"tile ({r},{c}) starved")
            if ons == 2 or offs == 2:
                want = OFF if ons == 2 else ON
                for (k, rr, cc), val in zip(edges, vals):
                    if val is UNKNOWN:
                        if want is ON:
                            changed, closed = board._set(k, rr, cc, ON, union=True,
                                                         log=True, uf=uf)
                            if changed and closed and uf.comp_size(rr * C + cc) != board.total:
                                raise Contradiction("forced ON would seal a premature sub-loop")
                        else:
                            changed, _ = board._set(k, rr, cc, OFF, union=False, log=True, uf=uf)
                        if changed:
                            for nb in board._adjacent(k, rr, cc):
                                if nb not in inq and board.tile[nb[0]][nb[1]] != "#":
                                    work.append(nb)
                                    inq.add(nb)
        # worklist drained — apply the sub-loop rule (part 2 only)
        if not allow_subloop_rule or uf is None:
            return True
        changed_any = False
        for r in range(R):
            for c in range(C):
                if board.tile[r][c] == "#":
                    continue
                for (k, rr, cc) in (("v", r, c), ("v", r + 1, c), ("h", r, c), ("h", r, c + 1)):
                    if board.get_edge(k, rr, cc) is not UNKNOWN:
                        continue
                    a, b = board._adjacent(k, rr, cc)
                    if uf.find(a[0] * C + a[1]) == uf.find(b[0] * C + b[1]):
                        # same component: this edge would seal a sub-loop...
                        if uf.comp_size(a[0] * C + a[1]) != board.total:
                            board._set(k, rr, cc, OFF, union=False, log=True)
                            for nb in board._adjacent(k, rr, cc):
                                if nb not in inq and board.tile[nb[0]][nb[1]] != "#":
                                    work.append(nb)
                                    inq.add(nb)
                            changed_any = True
        if not changed_any:
            return True


def unknown_edges(board: EdgeBoard):
    out = []
    for r in range(board.R + 1):
        for c in range(board.C):
            if board.v[r][c] is UNKNOWN:
                out.append(("v", r, c))
    for r in range(board.R):
        for c in range(board.C + 1):
            if board.h[r][c] is UNKNOWN:
                out.append(("h", r, c))
    return out


def final_check(board: EdgeBoard, uf: UnionFind):
    """Every trace tile exactly 2 ON edges, all in one closed component."""
    R, C = board.R, board.C
    for r in range(R):
        for c in range(C):
            if board.tile[r][c] == "#":
                continue
            edges = [("v", r, c), ("v", r + 1, c), ("h", r, c), ("h", r, c + 1)]
            vals = [board.get_edge(k, rr, cc) for (k, rr, cc) in edges]
            if any(v is UNKNOWN for v in vals):
                return False
            if sum(1 for v in vals if v is ON) != 2:
                return False
    root = None
    for r in range(R):
        for c in range(C):
            if board.tile[r][c] != "#":
                root = uf.find(r * C + c)
                break
        if root is not None:
            break
    for r in range(R):
        for c in range(C):
            if board.tile[r][c] != "#" and uf.find(r * C + c) != root:
                return False
    return True


def shape_from_edges(board: EdgeBoard, r, c):
    s = []
    for (k, rr, cc), name in zip((("v", r, c), ("v", r + 1, c), ("h", r, c), ("h", r, c + 1)),
                                 ("up", "down", "left", "right")):
        if board.get_edge(k, rr, cc) is ON:
            s.append(name)
    return tuple(s)


SHAPE_BY_SIDES = {
    ("down", "up"): "|", ("left", "right"): "-",
    ("down", "right"): "F", ("down", "left"): "7",
    ("right", "up"): "L", ("left", "up"): "J",
}


def cost(board: EdgeBoard, only_decided: bool):
    total = 0
    for r in range(board.R):
        for c in range(board.C):
            if board.tile[r][c] == "#":
                continue
            sides = shape_from_edges(board, r, c)
            if len(sides) != 2:
                if only_decided:
                    continue
                raise Contradiction(f"tile ({r},{c}) not decided: {sides}")
            shape = SHAPE_BY_SIDES[tuple(sorted(sides))]
            total += (1 + r + c * 1000) * COST[shape]
    return total


def _search(board: EdgeBoard, uf: UnionFind):
    """Tiny DFS over remaining UNKNOWN edges (usually none are left)."""
    unknowns = unknown_edges(board)
    if not unknowns:
        return final_check(board, uf)
    kind, r, c = unknowns[0]
    a, b = board._adjacent(kind, r, c)
    for val in (ON, OFF):
        mark = len(board.trail), len(uf.trail)
        try:
            board._set(kind, r, c, val, union=True, log=True, uf=uf)
            for nb in board._adjacent(kind, r, c):
                if board.tile[nb[0]][nb[1]] != "#":
                    pass
            propagate(board, uf, allow_subloop_rule=True)
            if _search(board, uf):
                return True
        except Contradiction:
            pass
        # undo
        while len(board.trail) > mark[0]:
            e = board.trail.pop()
            if e[0] == "e":
                _, k, rr, cc = e
                if k == "v":
                    board.v[rr][cc] = UNKNOWN
                else:
                    board.h[rr][cc] = UNKNOWN
        while len(uf.trail) > mark[1]:
            child, old_parent, root, old_size = uf.trail.pop()
            uf.parent[child] = old_parent
            uf.size[root] = old_size
    return False


def part1(lines):
    board = EdgeBoard(lines)
    uf = board._uf
    propagate(board, uf, allow_subloop_rule=False)
    return cost(board, only_decided=True)


def part2(lines):
    board = EdgeBoard(lines)
    uf = board._uf
    try:
        propagate(board, uf, allow_subloop_rule=True)
        ok = _search(board, uf)
    except Contradiction as e:
        print("contradiction:", e)
        return None
    if not ok:
        remaining = len(unknown_edges(board))
        print(f"no solution found ({remaining} edges still unknown)")
        return None
    return cost(board, only_decided=False)


if __name__ == "__main__":
    path = Path(__file__).parent / ("sample.txt" if len(sys.argv) > 1 and sys.argv[1].startswith("s") else "input.txt")
    lines = path.read_text().strip().splitlines()
    print("part1:", part1(lines))
    print("part2:", part2(lines))
