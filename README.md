# Exact Set Cover Benchmark (Python)

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/cryptokom-tech/exact-set-cover-benchmark/rank.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/cryptokom-tech/exact-set-cover-benchmark/reward.svg)](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the [make.fun](https://make.fun/c/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
bounty **Exact Set Cover Benchmark (Python)** — see the
[bounty page](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918).
Find the exact minimum number of subsets covering `{0..U-1}` for every
instance in a batch, as fast as possible.

## Usage

The grader runs one test per execution. It places the batch in
`/input/<id>.in` and reads the answers from `/output/<id>.out`
(`$MAKEFUN_INPUT_DIR` / `$MAKEFUN_OUTPUT_DIR` are honoured when set).
Without those directories the program reads stdin and writes stdout,
which is also how the brief's local check works:

```bash
python3 main.py < sample_in.txt
```

Input format: line 1 is `T` (1..64); each instance is a line `U M`
(1 ≤ U ≤ 40, 1 ≤ M ≤ 64) followed by `M` lines, each `k` followed by `k`
element indices. Output: one integer per instance — the minimum cover
size, or `-1` where no cover exists.

## Method

Exact iterative-deepening depth-first search over bitmask sets
(`main.py`, standard library only, deterministic, no network):

- **Preprocessing** — duplicate and dominated subsets are removed, and
  forced subsets (an element covered by exactly one subset) are taken
  repeatedly.
- **Branching** — the uncovered element with the fewest covering subsets
  (every subset containing it intersects the remaining universe, so no
  filtering is needed at a node).
- **Pruning** — three lower bounds (ceil(remaining / largest subset), a
  greedy packing bound, and the smallest k whose k largest subsets cover
  the remainder) plus a transposition table on remaining masks; a greedy
  cover caps the search depth.

## Verification

- Brief sample: `2`, `-1` — byte-exact.
- All 4 public kit examples byte-exact (brief, edges, practice batch of
  61 instances, large batch of 60 instances), in both stdin/stdout mode
  and file mode, deterministic across runs.
- 200 random small instances (U ≤ 18) checked against a brute-force
  DP — 0 mismatches; 7 generated hard batches (U = 30–40, M = 42–64,
  all hidden-test maker families) agree with an independent
  reference implementation.
- Local CPU (this machine, incl. interpreter start): practice batch
  0.68 s, large batch 0.56 s, edges 0.19 s — well inside the 1.7 s
  per-test cap.

## License

MIT — see [LICENSE](LICENSE).
