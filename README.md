# Exact Set Cover Benchmark (Python)

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/chnasa/exact-set-cover-benchmark-python-20261224/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/chnasa/exact-set-cover-benchmark-python-20261224/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in one Python file (standard library only,
deterministic, no network). Reads T cases from stdin; each case gives
U elements (U <= 40) and M subsets (M <= 64); prints the minimum number
of subsets covering all elements, or -1 when impossible, one integer
per line.

Method: bitmask representation; greedy upper bound against a
ceil(U / max subset size) lower bound for an immediate answer when they
meet; dominated-subset, essential-set and redundant-element reductions;
then iterative-deepening branch-and-bound that branches on the uncovered
element with the fewest covering subsets, prunes dominated branch gains,
and lower-bounds with a packing of elements no two of which share a
subset, memoising failed uncovered masks.

```sh
printf '2\n5 4\n3 0 1 2\n2 2 3\n2 3 4\n3 0 2 4\n4 3\n2 0 1\n2 1 2\n1 0\n' | python3 main.py
# 2
# -1
```

Verified locally against brute force on 1,920 small random cases and an
independent reachable-union DP on 40 medium cases, plus hard random
U=40/M=64 families across subset sizes 2-20.
