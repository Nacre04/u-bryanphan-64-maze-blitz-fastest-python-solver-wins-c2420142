"""64-Maze Blitz: fastest exact shortest-path solver for grid mazes.

Reads a batch of mazes from /input/<id>.in and writes one answer per maze
to /output/<id>.out: the fewest 4-directional steps from 'S' to 'E', or -1.

Speed comes from three pieces, picked per maze:
  * a flat bytearray grid padded with walls, so neighbours need no bounds
    checks and 'S'/'E' are found with C-speed bytes.find;
  * a bidirectional BFS (two deques, distance lists, smaller frontier
    first) that keeps the best meeting found and stops once no
    undiscovered path can beat it;
  * a bitset BFS (one Python int per grid, a bit per cell, neighbours by
    shifts) for open grids, where it is several times faster.

Only the standard library is used. No network, no randomness, no input
is read from anywhere but the mounted /input file (standard input is a
fallback for local checks only).
"""

import os
import sys
from collections import deque

INF = 1 << 30


def _bidir(grid, w, n, s, e):
    """Bidirectional BFS on the flat padded grid; returns steps or -1."""
    ds = [-1] * n
    de = [-1] * n
    ds[s] = 0
    de[e] = 0
    qs = deque([s])
    qe = deque([e])
    best = INF
    ns = 0
    ne = 0
    while qs and qe:
        if ns + ne >= best:
            break
        if len(qs) <= len(qe):
            for _ in range(len(qs)):
                u = qs.popleft()
                du = ns + 1
                v = u - 1
                if grid[v] != 35 and ds[v] == -1:
                    if de[v] != -1:
                        tot = du + de[v]
                        if tot < best:
                            best = tot
                    else:
                        ds[v] = du
                        qs.append(v)
                v = u + 1
                if grid[v] != 35 and ds[v] == -1:
                    if de[v] != -1:
                        tot = du + de[v]
                        if tot < best:
                            best = tot
                    else:
                        ds[v] = du
                        qs.append(v)
                v = u - w
                if grid[v] != 35 and ds[v] == -1:
                    if de[v] != -1:
                        tot = du + de[v]
                        if tot < best:
                            best = tot
                    else:
                        ds[v] = du
                        qs.append(v)
                v = u + w
                if grid[v] != 35 and ds[v] == -1:
                    if de[v] != -1:
                        tot = du + de[v]
                        if tot < best:
                            best = tot
                    else:
                        ds[v] = du
                        qs.append(v)
            ns += 1
        else:
            for _ in range(len(qe)):
                u = qe.popleft()
                du = ne + 1
                v = u - 1
                if grid[v] != 35 and de[v] == -1:
                    if ds[v] != -1:
                        tot = du + ds[v]
                        if tot < best:
                            best = tot
                    else:
                        de[v] = du
                        qe.append(v)
                v = u + 1
                if grid[v] != 35 and de[v] == -1:
                    if ds[v] != -1:
                        tot = du + ds[v]
                        if tot < best:
                            best = tot
                    else:
                        de[v] = du
                        qe.append(v)
                v = u - w
                if grid[v] != 35 and de[v] == -1:
                    if ds[v] != -1:
                        tot = du + ds[v]
                        if tot < best:
                            best = tot
                    else:
                        de[v] = du
                        qe.append(v)
                v = u + w
                if grid[v] != 35 and de[v] == -1:
                    if ds[v] != -1:
                        tot = du + ds[v]
                        if tot < best:
                            best = tot
                    else:
                        de[v] = du
                        qe.append(v)
            ne += 1
    return best if best != INF else -1


def _bitset(r, c, rows, s, e):
    """Bitset BFS: one big int holds the frontier, a bit per cell."""
    n = r * c
    full = (1 << n) - 1
    open_mask = 0
    first_col = 0
    last_col = 0
    for y, row in enumerate(rows):
        bits = (1 << c) - 1
        j = row.find(35)
        while j != -1:
            bits &= ~(1 << j)
            j = row.find(35, j + 1)
        open_mask |= bits << (y * c)
    for y in range(r):
        first_col |= 1 << (y * c)
        last_col |= 1 << (y * c + c - 1)
    not_first = full & ~first_col
    not_last = full & ~last_col
    front = 1 << s
    vis = front
    d = 0
    target = 1 << e
    while front:
        if front & target:
            return d
        front = (((front << 1) & not_first) | ((front >> 1) & not_last)
                 | ((front << c) & full) | (front >> c)) & open_mask & ~vis
        vis |= front
        d += 1
    return -1


def solve_maze(r, c, rows):
    """Shortest S-to-E path in one maze, or -1 when unreachable."""
    w = c + 2
    n = (r + 2) * w
    grid = bytearray(b'#' * n)
    for y, row in enumerate(rows):
        grid[(y + 1) * w + 1:(y + 1) * w + 1 + c] = row
    s = grid.find(83)
    e = grid.find(69)
    cells = r * c
    if cells >= 1000:
        walls = 0
        for row in rows:
            walls += row.count(35)
        if walls * 100 < 27 * cells:
            ns_open = (grid[s - 1] != 35) + (grid[s + 1] != 35)
            ns_open += (grid[s - w] != 35) + (grid[s + w] != 35)
            ne_open = (grid[e - 1] != 35) + (grid[e + 1] != 35)
            ne_open += (grid[e - w] != 35) + (grid[e + w] != 35)
            if ns_open >= 2 and ne_open >= 2:
                sy, sx = divmod(s, w)
                ey, ex = divmod(e, w)
                return _bitset(r, c, rows,
                               (sy - 1) * c + (sx - 1),
                               (ey - 1) * c + (ex - 1))
    return _bidir(grid, w, n, s, e)


def solve_batch(data):
    """Parse one batch (T, then R C + R rows per maze) and solve it."""
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        out.append(str(solve_maze(r, c, rows)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir('/input')
    except OSError:
        names = []
    for name in names:
        if name.endswith('.in'):
            in_path = os.path.join('/input', name)
            out_path = os.path.join('/output', name[:-3] + '.out')
            break
    if in_path is None:
        # Local check fallback: read standard input, print answers.
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()).decode())
        return
    with open(in_path, 'rb') as f:
        data = f.read()
    os.makedirs('/output', exist_ok=True)
    with open(out_path, 'wb') as f:
        f.write(solve_batch(data))


if __name__ == '__main__':
    main()
