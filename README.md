# Exact Set Cover Benchmark (Python)

Entry for the make.fun bounty
`u-luna-dev-exact-set-cover-benchmark-python-1efc1918`
("Exact Set Cover Benchmark (Python)").

For each instance in a batch, finds the exact minimum number of subsets
whose union is the whole universe (overlap allowed), or -1 when some
element is in no subset. Subsets are Python integer bitmasks.

Approach: essential-subset and dominated-subset reduction (iterated),
elements relabelled by ascending conflict size, then iterative
deepening from a lower bound combining largest-subset sizes and a
maximal packing of pairwise subset-disjoint elements. The depth-first
decision search branches on a low-degree uncovered element, orders
candidate subsets by dynamic coverage, drops candidates dominated on
the uncovered part, and prunes with a packing bound, a top-gains bound
(the largest coverages must add up to the uncovered count) and
memoised failures.

## Run

As graded: reads `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`), same `<id>`.

Locally, with no input file present it falls back to stdin -> stdout:

```
python3 -P -s main.py < sample_in.txt
```

Python 3.13, standard library only, no network.

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/MiftzAphonk/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/MiftzAphonk/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the [make.fun bounty](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918): Exact Set Cover Benchmark (Python).
