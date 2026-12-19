import os
import sys

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton peer elimination + full arc consistency on every
# inequality), hidden-single deduction in every row/column,
# then MRV branching. Reads /input/<id>.in, writes /output/<id>.out;
# with no input directory it reads stdin and writes stdout instead.

_STRUCT = {}


def _structure(n):
    got = _STRUCT.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    cell_units = tuple((r, n + c) for r in range(n) for c in range(n))
    got = (tuple(peers), tuple(units), cell_units)
    _STRUCT[n] = got
    return got


def solve(n, grid, ineq):
    """grid: list of n*n ints (0 = empty). ineq: list of (a, b) meaning
    cell a < cell b. Returns list of n*n solved values."""
    peers, units, cell_units = _structure(n)
    m = n * n
    full = (1 << n) - 1
    # adjacency: for each cell, the (lo, hi) inequality pairs it
    # takes part in, lo < hi.
    adj = [[] for _ in range(m)]
    for a, b in ineq:
        adj[a].append((a, b))
        adj[b].append((a, b))
    adj = [tuple(x) for x in adj]
    degree = [len(adj[i]) for i in range(m)]

    def propagate(dom, stack):
        # stack holds cells whose domain just shrank.
        inq = bytearray(m)
        dirty = bytearray(2 * n)
        for i in stack:
            inq[i] = 1
            u, v = cell_units[i]
            dirty[u] = 1
            dirty[v] = 1
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    # singleton: value leaves row and column
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & ~d
                            if nd == 0:
                                return False
                            dom[p] = nd
                            u, v = cell_units[p]
                            dirty[u] = 1
                            dirty[v] = 1
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                for lo, hi in adj[i]:
                    # lo < hi: lo must stay below hi's largest value,
                    # hi must stay above lo's smallest value. For a
                    # strict < this is full arc consistency.
                    hd = dom[hi]
                    allowed_lo = (1 << (hd.bit_length() - 1)) - 1
                    ld = dom[lo]
                    nd = ld & allowed_lo
                    if nd != ld:
                        if nd == 0:
                            return False
                        dom[lo] = nd
                        ld = nd
                        u, v = cell_units[lo]
                        dirty[u] = 1
                        dirty[v] = 1
                        if not inq[lo]:
                            inq[lo] = 1
                            stack.append(lo)
                    min_lo = (ld & -ld).bit_length()
                    nd = hd & ~((1 << min_lo) - 1)
                    if nd != hd:
                        if nd == 0:
                            return False
                        dom[hi] = nd
                        u, v = cell_units[hi]
                        dirty[u] = 1
                        dirty[v] = 1
                        if not inq[hi]:
                            inq[hi] = 1
                            stack.append(hi)
            # hidden singles: a value that fits in exactly one cell of
            # a row/column must go there; a value fitting nowhere is
            # a contradiction.
            # Only units touched since the last scan can hold a new
            # hidden single: the parent state was already scanned.
            forced = None
            todo = [units[u] for u in range(2 * n) if dirty[u]]
            dirty = bytearray(2 * n)
            for unit in todo:
                once = 0
                twice = 0
                sing = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                    if d & (d - 1) == 0:
                        sing |= d
                if once != full:
                    return False
                hs = once & ~twice & ~sing
                while hs:
                    bit = hs & -hs
                    hs ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if forced is None:
                                forced = {}
                            prev = forced.get(i)
                            if prev is not None and prev != bit:
                                return False
                            forced[i] = bit
                            break
            if not forced:
                return True
            for i, bit in forced.items():
                if dom[i] != bit:
                    dom[i] = bit
                    u, v = cell_units[i]
                    dirty[u] = 1
                    dirty[v] = 1
                    if not inq[i]:
                        inq[i] = 1
                        stack.append(i)

    def search(dom, changed):
        if not propagate(dom, changed):
            return None
        # MRV branch cell, tie-broken by inequality degree.
        best = -1
        best_key = None
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                key = (d.bit_count(), -degree[i])
                if best_key is None or key < best_key:
                    best_key = key
                    best = i
                    if key[0] == 2 and degree[i] >= 3:
                        break
        if best < 0:
            return dom
        d = dom[best]
        # Least-constraining value first: fewest peer domains that
        # still contain the value. (Measured faster than ascending
        # value order on practice + generated minimal batches.)
        vals = []
        dd = d
        while dd:
            bit = dd & -dd
            dd ^= bit
            cnt = 0
            for p in peers[best]:
                if dom[p] & bit:
                    cnt += 1
            vals.append((cnt, bit))
        vals.sort()
        for _, bit in vals:
            nd = dom[:]
            nd[best] = bit
            got = search(nd, [best])
            if got is not None:
                return got
        return None

    dom0 = [full] * m
    changed = []
    seen = bytearray(m)
    for i, v in enumerate(grid):
        if v:
            dom0[i] = 1 << (v - 1)
            changed.append(i)
            seen[i] = 1
    for a, b in ineq:
        for i in (a, b):
            if not seen[i]:
                seen[i] = 1
                changed.append(i)
    solved = search(dom0, changed)
    return [d.bit_length() for d in solved]


def run(data):
    nums = list(map(int, data.split()))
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
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = run(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "wb") as fh:
                fh.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
