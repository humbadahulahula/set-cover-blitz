"""Exact minimum set cover solver.

Reads T instances from stdin. Each instance gives a universe size U and
M subsets; the answer printed per instance is the smallest number of
subsets covering every element, or -1 when some element is uncoverable.

Method: bitmask branch and bound. Duplicate and dominated subsets are
dropped, elements covered by a single subset force that subset, a greedy
cover gives the first upper bound, and the search branches on the
uncovered element with the fewest covering subsets. Two lower bounds
prune the search: a counting bound (uncovered elements over the largest
new coverage) and a packing bound (elements no two of which one subset
can cover together each need their own subset).
"""

import sys

sys.setrecursionlimit(10000)


def solve_one(universe, subsets):
    full = (1 << universe) - 1
    # Drop empty and duplicate subsets; impossible if union is not full.
    masks = list({m for m in subsets if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop dominated subsets: m is useless if another subset covers a
    # superset of m (keeping one copy of each maximal mask).
    masks.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in masks:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = kept

    forced = 0
    covered = 0
    # Repeatedly force subsets that are the only cover of some element.
    while True:
        counts = [0] * universe
        last = [-1] * universe
        for i, m in enumerate(masks):
            rest = m & ~covered
            while rest:
                bit = rest & -rest
                e = bit.bit_length() - 1
                counts[e] += 1
                last[e] = i
                rest ^= bit
        pick = -1
        for e in range(universe):
            if not (covered >> e) & 1 and counts[e] == 1:
                pick = last[e]
                break
        if pick < 0:
            break
        forced += 1
        covered |= masks[pick]
        masks.pop(pick)
        if covered == full:
            return forced
    if covered == full:
        return forced

    # Restrict to still-uncovered elements, remapped to dense indices.
    remaining = [e for e in range(universe) if not (covered >> e) & 1]
    n = len(remaining)
    remap = {e: i for i, e in enumerate(remaining)}
    dense = []
    for m in masks:
        d = 0
        rest = m & ~covered
        while rest:
            bit = rest & -rest
            d |= 1 << remap[bit.bit_length() - 1]
            rest ^= bit
        if d:
            dense.append(d)
    dense = list(set(dense))
    dense.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in dense:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = kept
    full = (1 << n) - 1

    # coverers[e]: indices of subsets containing e.
    # together[e]: elements sharing some subset with e (packing bound).
    coverers = [[] for _ in range(n)]
    together = [0] * n
    for i, m in enumerate(masks):
        rest = m
        while rest:
            bit = rest & -rest
            e = bit.bit_length() - 1
            coverers[e].append(i)
            together[e] |= m
            rest ^= bit

    # Greedy upper bound.
    best = 0
    uncovered = full
    while uncovered:
        pick = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~pick
        best += 1

    # Branch and bound. The packing bound is the stronger prune on most
    # instances; the counting bound is nearly free, so apply both.
    def search(uncovered, chosen):
        nonlocal best
        if not uncovered:
            if chosen < best:
                best = chosen
            return
        if chosen + 1 >= best:
            return
        # Packing bound: greedily collect uncovered elements pairwise
        # impossible to cover with one subset.
        pool = uncovered
        packing = 0
        while pool:
            bit = pool & -pool
            packing += 1
            if chosen + packing >= best:
                return
            pool &= ~together[bit.bit_length() - 1]
        # Counting bound.
        widest = 0
        for m in masks:
            c = (m & uncovered).bit_count()
            if c > widest:
                widest = c
        need = -(-uncovered.bit_count() // widest)
        if chosen + need >= best:
            return
        # Branch on the uncovered element with fewest covering subsets.
        branch = None
        rest = uncovered
        while rest:
            bit = rest & -rest
            e = bit.bit_length() - 1
            options = coverers[e]
            if branch is None or len(options) < len(branch):
                branch = options
                if len(options) == 2:
                    break
            rest ^= bit
        # Try the subsets covering the most new elements first so good
        # solutions (and tighter bounds) arrive early.
        ordered = sorted(
            branch, key=lambda i: (masks[i] & uncovered).bit_count(), reverse=True
        )
        for i in ordered:
            search(uncovered & ~masks[i], chosen + 1)

    search(full, 0)
    return forced + best


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 1
    out = []
    for _ in range(data[0]):
        universe, count = data[pos], data[pos + 1]
        pos += 2
        subsets = []
        for _ in range(count):
            k = data[pos]
            pos += 1
            mask = 0
            for e in data[pos:pos + k]:
                mask |= 1 << e
            pos += k
            subsets.append(mask)
        out.append(str(solve_one(universe, subsets)))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
