"""Minimum set cover, solved exactly, fast.

Stdin format: an integer T, then T instances.  An instance is
"U M" (universe of U elements numbered 0..U-1, M subsets) followed
by M subsets, each written as "k" and then k element numbers.
For every instance one line is printed: the size of a smallest
collection of subsets covering the whole universe, or -1 if the
subsets between them miss some element.

Strategy
--------
Every subset becomes a bitmask in a Python int.

* Reduction: empty/duplicate subsets vanish, and a subset contained
  in another subset is never needed, so only maximal masks survive.
* Forcing: an uncovered element that lies in just one surviving
  subset forces that subset into every cover; take it and repeat.
* Search: branch and bound over the remaining elements (renumbered
  densely).  A greedy pass supplies the first upper bound.  The
  search always branches on the uncovered element with the fewest
  covering subsets and tries those subsets widest-new-coverage
  first.  Pruning uses two lower bounds that never overestimate:
  a packing bound (elements that pairwise cannot share a subset
  each demand a distinct subset) and a counting bound (uncovered
  elements over the most new elements one subset can add).
  Exhausting the pruned tree proves the best cover found optimal.
"""

import sys

sys.setrecursionlimit(10000)


def maximal_only(masks):
    """Drop duplicates and any mask that is a subset of another mask."""
    ordered = sorted(set(masks), key=int.bit_count, reverse=True)
    kept = []
    for mask in ordered:
        if not any(mask & ~other == 0 for other in kept):
            kept.append(mask)
    return kept


def minimum_cover(universe, subsets):
    """Size of a smallest cover of range(universe), or -1 if impossible."""
    if universe <= 0:
        return 0  # nothing to cover
    full = (1 << universe) - 1
    masks = [mask & full for mask in subsets if mask & full]

    covered_by_all = 0
    for mask in masks:
        covered_by_all |= mask
    if covered_by_all != full:
        return -1

    masks = maximal_only(masks)

    # Take every forced subset: the sole cover of some element.
    taken = 0
    covered = 0
    while covered != full:
        cover_count = [0] * universe
        sole_cover = [-1] * universe
        for index, mask in enumerate(masks):
            todo = mask & ~covered
            while todo:
                lowest = todo & -todo
                element = lowest.bit_length() - 1
                cover_count[element] += 1
                sole_cover[element] = index
                todo ^= lowest
        forced_index = -1
        for element in range(universe):
            if not (covered >> element) & 1 and cover_count[element] == 1:
                forced_index = sole_cover[element]
                break
        if forced_index < 0:
            break
        taken += 1
        covered |= masks.pop(forced_index)
    if covered == full:
        return taken

    # Renumber the uncovered elements 0..n-1 and shrink the masks.
    left = [e for e in range(universe) if not (covered >> e) & 1]
    renumber = {element: i for i, element in enumerate(left)}
    shrunk_masks = []
    for mask in masks:
        shrunk = 0
        todo = mask & ~covered
        while todo:
            lowest = todo & -todo
            shrunk |= 1 << renumber[lowest.bit_length() - 1]
            todo ^= lowest
        if shrunk:
            shrunk_masks.append(shrunk)
    masks = maximal_only(shrunk_masks)
    n = len(left)
    full = (1 << n) - 1

    # For each element: which subsets contain it, and which elements
    # can share a subset with it (for the packing bound).
    containing = [[] for _ in range(n)]
    can_share = [0] * n
    for index, mask in enumerate(masks):
        todo = mask
        while todo:
            lowest = todo & -todo
            element = lowest.bit_length() - 1
            containing[element].append(index)
            can_share[element] |= mask
            todo ^= lowest

    # Greedy cover = first upper bound.
    best = 0
    uncovered = full
    while uncovered:
        widest = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~widest
        best += 1

    def search(uncovered, chosen):
        nonlocal best
        if uncovered == 0:
            best = min(best, chosen)
            return
        if chosen + 1 >= best:
            return

        # Packing bound.
        pool = uncovered
        packing = 0
        while pool:
            lowest = pool & -pool
            packing += 1
            if chosen + packing >= best:
                return
            pool &= ~can_share[lowest.bit_length() - 1]

        # Counting bound.
        widest_new = max((m & uncovered).bit_count() for m in masks)
        still_needed = -(-uncovered.bit_count() // widest_new)
        if chosen + still_needed >= best:
            return

        # Branch on the hardest uncovered element.
        options = None
        todo = uncovered
        while todo:
            lowest = todo & -todo
            candidates = containing[lowest.bit_length() - 1]
            if options is None or len(candidates) < len(options):
                options = candidates
                if len(candidates) == 2:
                    break
            todo ^= lowest

        for index in sorted(
            options,
            key=lambda i: (masks[i] & uncovered).bit_count(),
            reverse=True,
        ):
            search(uncovered & ~masks[index], chosen + 1)

    search(full, 0)
    return taken + best


def main():
    numbers = list(map(int, sys.stdin.buffer.read().split()))
    if not numbers:
        return
    cursor = 1
    lines = []
    for _ in range(numbers[0]):
        universe, subset_count = numbers[cursor], numbers[cursor + 1]
        cursor += 2
        subsets = []
        for _ in range(subset_count):
            size = numbers[cursor]
            cursor += 1
            mask = 0
            for element in numbers[cursor:cursor + size]:
                mask |= 1 << element
            cursor += size
            subsets.append(mask)
        lines.append(str(minimum_cover(universe, subsets)))
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
