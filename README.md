# set-cover-blitz

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/humbadahulahula/set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/humbadahulahula/set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact set cover blitz solver in pure Python (no dependencies):
minimum number of subsets covering each universe, proven optimal,
not approximated.

## Input / output

Stdin: `T` instances. Each instance starts with `U M` (universe size,
subset count), then `M` subsets, each as `k` followed by `k` element
ids in `0..U-1`. Stdout: one answer per instance — the minimum cover
size, or `-1` if some element is in no subset.

```text
2
5 4
3 0 1 2
2 2 3
2 3 4
1 4
3 2
1 0
1 1
```

prints `2` then `-1`.

## How it works

Subsets are integer bitmasks. Dominated subsets are removed and
forced subsets (the only cover of some element) are taken before the
search. Branch and bound does the proving, branching on the uncovered
element with the fewest covering subsets, seeded by a greedy upper
bound and pruned by packing and counting lower bounds to keep CPU
time down.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
