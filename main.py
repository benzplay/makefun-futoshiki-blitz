#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles and writes the solved grids.
Primary contract (grading): every /input/<id>.in -> /output/<id>.out.
Fallback (running by hand): read stdin, write stdout.

Method: bitmask domains per cell, queue-driven propagation of
row/column all-different singletons and inequality bounds through
empty cells (a < b forces a below b's current maximum and b above
a's current minimum), hidden-single scans per row/column, then MRV
branching on the smallest domain.
"""
import os
import sys


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        grid = nums[pos:pos + m]
        pos += m
        cons = nums[pos:pos + 4 * k]
        pos += 4 * k
        sol = solve_one(n, grid, cons)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def solve_one(n, grid, cons):
    m = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    peers = []
    for i in range(m):
        r, c = divmod(i, n)
        ps = [r * n + cc for cc in range(n) if cc != c]
        ps += [rr * n + c for rr in range(n) if rr != r]
        peers.append(ps)
    gt = [[] for _ in range(m)]  # gt[a]: cells that must exceed a
    lt = [[] for _ in range(m)]  # lt[b]: cells that must be below b
    for j in range(0, len(cons), 4):
        a = cons[j] * n + cons[j + 1]
        b = cons[j + 2] * n + cons[j + 3]
        gt[a].append(b)
        lt[b].append(a)

    # Static bounds from longest inequality chains through each cell.
    low = [0] * m
    high = [0] * m

    def chain_down(i, seen):
        if low[i]:
            return low[i]
        best = 1
        for a in lt[i]:
            if a not in seen:
                seen.add(a)
                v = chain_down(a, seen) + 1
                seen.discard(a)
                if v > best:
                    best = v
        low[i] = best
        return best

    def chain_up(i, seen):
        if high[i]:
            return high[i]
        best = 1
        for b in gt[i]:
            if b not in seen:
                seen.add(b)
                v = chain_up(b, seen) + 1
                seen.discard(b)
                if v > best:
                    best = v
        high[i] = best
        return best

    dom = [0] * m
    for i in range(m):
        v = grid[i]
        if v:
            dom[i] = 1 << v
        else:
            lo = chain_down(i, {i})
            hi = n + 1 - chain_up(i, {i})
            mask = 0
            for v in range(lo, hi + 1):
                mask |= 1 << v
            dom[i] = mask & full

    # Precomputed bound masks: above[v] = values > v, below[v] = < v.
    above = [full & ~((1 << (v + 1)) - 1) for v in range(n + 1)]
    below = [(1 << v) - 2 for v in range(n + 2)]
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]

    def propagate(dom, queue):
        in_q = bytearray(m)
        for i in queue:
            in_q[i] = 1
        while True:
            head = 0
            while head < len(queue):
                i = queue[head]
                head += 1
                in_q[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: clear peers
                    for p in peers[i]:
                        if dom[p] & d:
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            if not in_q[p]:
                                in_q[p] = 1
                                queue.append(p)
                lo = (d & -d).bit_length() - 1   # smallest possible
                hi = d.bit_length() - 1          # largest possible
                ab = above[lo]
                for b in gt[i]:
                    nd = dom[b] & ab
                    if nd != dom[b]:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not in_q[b]:
                            in_q[b] = 1
                            queue.append(b)
                be = below[hi]
                for a in lt[i]:
                    nd = dom[a] & be
                    if nd != dom[a]:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not in_q[a]:
                            in_q[a] = 1
                            queue.append(a)
            # Hidden singles: a value that fits in only one cell of a
            # row/column is forced there. seen_once & ~seen_twice is
            # exactly the set of such values; drop already-assigned.
            queue = []
            for unit in units:
                seen_once = 0
                seen_twice = 0
                assigned = 0
                for i in unit:
                    d = dom[i]
                    seen_twice |= seen_once & d
                    seen_once |= d
                    if d & (d - 1) == 0:
                        assigned |= d
                if seen_once != full:
                    return False
                hidden = seen_once & ~seen_twice & ~assigned
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                if not in_q[i]:
                                    in_q[i] = 1
                                    queue.append(i)
                            break
            if not queue:
                return True

    def search(dom):
        # MRV: branch on the smallest domain with >1 value.
        best = -1
        best_size = n + 1
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                size = d.bit_count()
                if size < best_size:
                    best_size = size
                    best = i
                    if size == 2:
                        break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                res = search(nd)
                if res is not None:
                    return res
        return None

    if not propagate(dom, list(range(m))):
        return grid
    sol = search(dom)
    if sol is None:
        return grid
    return [d.bit_length() - 1 for d in sol]


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in sorted(names):
            with open(os.path.join("/input", name), "rb") as fh:
                data = fh.read()
            text = solve_batch(data)
            with open(os.path.join("/output", name[:-3] + ".out"),
                      "w") as fh:
                fh.write(text)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
