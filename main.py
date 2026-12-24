"""Exact minimum set cover solver.

Reads a batch of set cover instances and writes the minimum number of
subsets covering {0..U-1} for each, or -1 where no cover exists.

Input (one batch): line 1 is T (1..64); each instance is a line "U M"
(1<=U<=40, 1<=M<=64) followed by M lines, each "k e1 e2 ... ek".
Output: T lines, one integer per instance, in input order.

Grading mode (make.fun): the batch is read from the single file in
$MAKEFUN_INPUT_DIR (or /input) and the answers are written to the file
with the same name in $MAKEFUN_OUTPUT_DIR (or /output). When neither
directory exists, stdin/stdout are used instead (the brief's local check).

Method: exact iterative-deepening depth-first search over bitmask sets.
Preprocessing removes duplicate and dominated subsets and repeatedly
takes forced subsets (an element covered by exactly one subset).
Branching picks the uncovered element with the fewest covering subsets.
Pruning uses three lower bounds: ceil(remaining / largest subset), a
greedy packing bound (elements no two of which share a subset), and the
smallest k whose k largest subsets cover the remaining elements; plus a
transposition table on remaining masks. A greedy cover caps the search
depth. Standard library only; deterministic; no network.
"""

import os
import sys

sys.setrecursionlimit(10000)


def _dominate(masks):
    """Drop every subset contained in another (masks sorted by size desc)."""
    kept = []
    for m in masks:
        sub = False
        for k in kept:
            if m | k == k:
                sub = True
                break
        if not sub:
            kept.append(m)
    return kept


def _prepare(U, masks):
    """Dedupe, drop empty/dominated subsets, take forced subsets.
    Returns (remaining_mask, masks, taken) or (0, [], taken) if covered."""
    masks = sorted(set(m for m in masks if m), key=lambda m: -m.bit_count())
    full = (1 << U) - 1
    taken = 0
    masks = _dominate(masks)
    while True:
        cnt = {}
        owner = {}
        for m in masks:
            mm = m
            while mm:
                b = mm & -mm
                e = b.bit_length() - 1
                cnt[e] = cnt.get(e, 0) + 1
                owner[e] = m
                mm ^= b
        pick = None
        for e, c in cnt.items():
            if c == 1:
                pick = owner[e]
                break
        if pick is None:
            break
        taken += 1
        full &= ~pick
        if full == 0:
            return 0, [], taken
        masks = sorted(set(m & full for m in masks if m & full),
                       key=lambda m: -m.bit_count())
        masks = _dominate(masks)
    return full, masks, taken


def _greedy_ub(rem, masks):
    r = rem
    n = 0
    while r:
        best = 0
        bestc = 0
        for m in masks:
            c = (m & r).bit_count()
            if c > bestc:
                bestc = c
                best = m
        if bestc == 0:
            return None
        r &= ~best
        n += 1
    return n


def solve_one(U, masks):
    union = 0
    for m in masks:
        union |= m
    full0 = (1 << U) - 1
    if union != full0:
        return -1
    if any(m == full0 for m in masks):
        return 1
    full, masks, taken = _prepare(U, masks)
    if full == 0:
        return taken
    by_el = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            by_el[b.bit_length() - 1].append(m)
            mm ^= b
    maxsize = max(m.bit_count() for m in masks)
    conflict = [0] * U
    for e in range(U):
        u = 0
        for m in by_el[e]:
            u |= m
        conflict[e] = u
    sizes = sorted((m.bit_count() for m in masks), reverse=True)
    pref = [0]
    for s in sizes:
        pref.append(pref[-1] + s)
    plen = len(pref) - 1
    seen = {}
    bl = by_el
    conf = conflict
    seen_get = seen.get

    def dfs(rem, d):
        if rem == 0:
            return True
        if d == 0:
            return False
        n = rem.bit_count()
        b = (n + maxsize - 1) // maxsize
        if b <= d:
            c = 0
            r = rem
            while r:
                bb = r & -r
                c += 1
                if c > d:
                    break
                r &= ~conf[bb.bit_length() - 1]
            if c > b:
                b = c
        if b <= d:
            lo, hi = 1, plen
            k = plen
            while lo <= hi:
                mid = (lo + hi) // 2
                if pref[mid] >= n:
                    k = mid
                    hi = mid - 1
                else:
                    lo = mid + 1
            if k > b:
                b = k
        if b > d:
            return False
        prev = seen_get(rem)
        if prev is not None and prev >= d:
            return False
        seen[rem] = d
        # Branch on the uncovered element with the fewest covering subsets.
        # Every subset in by_el[e] contains e, and e is uncovered, so all of
        # them intersect rem: no filtering is needed here.
        best = None
        bestn = 1 << 30
        mm = rem
        while mm:
            bb = mm & -mm
            e = bb.bit_length() - 1
            mm ^= bb
            nn = len(bl[e])
            if nn == 0:
                return False
            if nn < bestn:
                bestn = nn
                best = bl[e]
                if nn == 1:
                    break
        for m in best:
            if dfs(rem & ~m, d - 1):
                return True
        return False

    # Root lower bound: max of the three bounds on the full universe.
    n = full.bit_count()
    lo = (n + maxsize - 1) // maxsize
    c = 0
    r = full
    while r:
        bb = r & -r
        c += 1
        r &= ~conf[bb.bit_length() - 1]
    if c > lo:
        lo = c
    lo2, hi2 = 1, plen
    k = plen
    while lo2 <= hi2:
        mid = (lo2 + hi2) // 2
        if pref[mid] >= n:
            k = mid
            hi2 = mid - 1
        else:
            lo2 = mid + 1
    if k > lo:
        lo = k
    ub = _greedy_ub(full, masks)
    if ub is not None and lo >= ub:
        return taken + lo
    hi = ub if ub is not None else len(masks)
    for d in range(lo, hi + 1):
        seen.clear()
        if dfs(full, d):
            return taken + d
    if ub is not None:
        return taken + ub
    return -1


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        U, M = nums[i], nums[i + 1]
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
        out.append(str(solve_one(U, masks)))
    return "\n".join(out) + "\n"


def _find_input():
    d = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    if os.path.isdir(d):
        fs = sorted(os.listdir(d))
        if fs:
            return os.path.join(d, fs[0]), fs[0]
    return None, None


def main():
    in_path, name = _find_input()
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    result = solve_batch(data)
    od = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if in_path is not None and os.path.isdir(od):
        # Input is /input/<id>.in, output is /output/<id>.out (same <id>).
        out_name = os.path.splitext(name)[0] + ".out"
        with open(os.path.join(od, out_name), "w") as f:
            f.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
