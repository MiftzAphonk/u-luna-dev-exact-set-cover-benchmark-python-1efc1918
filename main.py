"""Exact minimum set cover, batch solver.

Entry for the make.fun bounty "Exact Set Cover Benchmark (Python)"
(u-luna-dev-exact-set-cover-benchmark-python-1efc1918).

Reads /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes /output/<id>.out
(or $MAKEFUN_OUTPUT_DIR); falls back to stdin -> stdout when no input
file is present.  Overlap between chosen subsets is allowed; the answer
per instance is the fewest subsets covering the universe, or -1.

Method: essential-subset and dominated-subset reduction, elements
relabelled by ascending conflict size, then iterative deepening from a
lower bound (largest-subset sizes and a maximal packing of pairwise
subset-disjoint elements).  The depth-first decision search branches on
a low-degree uncovered element, orders candidate subsets by dynamic
coverage, drops candidates dominated on the uncovered part, and prunes
with a packing bound, a top-gains bound and memoised failures.
"""

import os
import sys


def solve(U, masks):
    """Minimum cover size of universe {0..U-1} by masks, or -1."""
    full = (1 << U) - 1
    uniq = list({m for m in masks if m})
    union = 0
    for m in uniq:
        union |= m
    if union != full:
        return -1
    if full in uniq:
        return 1

    # Reduce: take essential subsets (sole cover of an element) and
    # drop dominated subsets (a subset of another is never needed),
    # iterating because each reduction can enable the other.
    base = 0
    unc = full
    while True:
        elem0 = {}
        for m in uniq:
            x = m
            while x:
                b = x & -x
                e = b.bit_length() - 1
                lst = elem0.get(e)
                if lst is None:
                    elem0[e] = [m]
                else:
                    lst.append(m)
                x ^= b
        ess = {c[0] for c in elem0.values() if len(c) == 1}
        if ess:
            base += len(ess)
            for m in ess:
                unc &= ~m
            if not unc:
                return base
            uniq = list({m & unc for m in uniq if m & unc})
            if unc in uniq:
                return base + 1
            continue
        uniq.sort(key=int.bit_count, reverse=True)
        kept = []
        for m in uniq:
            for k in kept:
                if not m & ~k:
                    break
            else:
                kept.append(m)
        if len(kept) < len(uniq):
            uniq = kept
            continue
        break

    # Relabel elements by ascending conflict size (elements sharing a
    # subset with it), then degree: the lowest uncovered bit is then a
    # well-constrained branch element and a greedy packing in label
    # order is a simple lowest-bit loop.
    elem_d = {}
    for m in uniq:
        x = m
        while x:
            b = x & -x
            e = b.bit_length() - 1
            lst = elem_d.get(e)
            if lst is None:
                elem_d[e] = [m]
            else:
                lst.append(m)
            x ^= b
    conf = {}
    for e, lst in elem_d.items():
        c = 0
        for m in lst:
            c |= m
        conf[e] = c.bit_count()
    elems = sorted(elem_d, key=lambda e: (conf[e], len(elem_d[e])))
    newbit = {e: 1 << i for i, e in enumerate(elems)}
    masks = []
    for m in uniq:
        nm = 0
        x = m
        while x:
            b = x & -x
            nm |= newbit[b.bit_length() - 1]
            x ^= b
        masks.append(nm)
    masks.sort(key=int.bit_count, reverse=True)
    n = len(elems)

    elem = [[] for _ in range(n)]  # element -> subset indices
    sizes = []
    for j, m in enumerate(masks):
        sizes.append(m.bit_count())
        x = m
        while x:
            b = x & -x
            elem[b.bit_length() - 1].append(j)
            x ^= b
    maxsize = sizes[0]
    conflict = []
    for lst in elem:
        c = 0
        for j in lst:
            c |= masks[j]
        conflict.append(c)
    deg = [len(lst) for lst in elem]

    # Lower bound: largest subsets' sizes must add up to n, and a
    # maximal packing of pairwise subset-disjoint elements needs a
    # distinct subset per packed element.
    acc = lb = 0
    for s in sizes:
        acc += s
        lb += 1
        if acc >= n:
            break
    avail = (1 << n) - 1
    cnt = 0
    while avail:
        b = avail & -avail
        cnt += 1
        avail &= ~conflict[b.bit_length() - 1]
    if cnt > lb:
        lb = cnt

    memo = {}

    def dfs(u, rem, pc, elem=elem, conflict=conflict, memo=memo,
            masks=masks, maxsize=maxsize, deg=deg):
        if not u:
            return True
        if rem == 1:
            for j in elem[(u & -u).bit_length() - 1]:
                if not u & ~masks[j]:
                    return True
            return False
        if (pc + maxsize - 1) // maxsize > rem:
            return False
        prev = memo.get(u)
        if prev is not None and prev >= rem:
            return False
        # Packing bound on the uncovered part.
        avail = u
        cnt = 0
        while avail:
            b = avail & -avail
            cnt += 1
            if cnt > rem:
                memo[u] = rem
                return False
            avail &= ~conflict[b.bit_length() - 1]
        # Top-gains bound: the rem largest coverages of u must add
        # up to pc.  Gains are reused to order the candidates.
        gains = None
        if rem <= 3:
            gains = [(m & u).bit_count() for m in masks]
            top = gains.copy()
            top.sort(reverse=True)
            if sum(top[:rem]) < pc:
                memo[u] = rem
                return False
        # Branch on a low-degree element among the first few
        # uncovered bits (labels are already conflict-sorted).
        best_e = (u & -u).bit_length() - 1
        best_d = deg[best_e]
        x = u
        examined = 0
        while x and examined < 8:
            b = x & -x
            e = b.bit_length() - 1
            examined += 1
            if deg[e] < best_d:
                best_d = deg[e]
                best_e = e
                if best_d <= 2:
                    break
            x ^= b
        cidx = elem[best_e]
        if len(cidx) > 1:
            if gains is not None:
                cand = sorted(cidx, key=gains.__getitem__, reverse=True)
            else:
                cand = sorted(cidx,
                              key=lambda j: (masks[j] & u).bit_count(),
                              reverse=True)
            # Drop candidates dominated on the uncovered part.
            keep = []
            kept_cs = []
            for j in cand:
                cm = masks[j] & u
                for kc in kept_cs:
                    if not cm & ~kc:
                        break
                else:
                    keep.append(j)
                    kept_cs.append(cm)
            cand = keep
        else:
            cand = cidx
        rem1 = rem - 1
        for j in cand:
            m = masks[j]
            gain = gains[j] if gains is not None else (m & u).bit_count()
            if dfs(u & ~m, rem1, pc - gain):
                return True
        if memo.get(u, -1) < rem:
            memo[u] = rem
        return False

    k = lb
    full_n = (1 << n) - 1
    while True:
        if dfs(full_n, k, n):
            return base + k
        k += 1


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        U = nums[i]
        M = nums[i + 1]
        i += 2
        masks = []
        for _ in range(M):
            k = nums[i]
            i += 1
            m = 0
            for _ in range(k):
                m |= 1 << nums[i]
                i += 1
            masks.append(m)
        out.append(str(solve(U, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    try:
        for fn in os.listdir(in_dir):
            if fn.endswith(".in"):
                name = fn
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve_batch(data))


if __name__ == "__main__":
    main()
