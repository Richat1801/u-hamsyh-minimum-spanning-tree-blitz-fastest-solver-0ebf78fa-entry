# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Richat1801/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Richat1801/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa):
an exact minimum spanning tree solver in pure Python 3.13 (standard library
only), timed against every other passing entry — fastest CPU time wins.

## What it does

`main.py` reads the single graph file in `/input` (`<id>.in`: first line
`n m`, then `m` lines of `u v w`) and writes one line to `/output/<id>.out`:
the exact total weight of a minimum spanning tree, or `-1` when the graph is
disconnected. A single vertex answers `0`. Weights run up to 2^62 − 1 and the
answer can pass 2^63; everything is exact integer arithmetic, printed in full.

## How it is fast

- **Kruskal with early exit** — edges are swept in weight order with a
  union-find (path halving, union by size) and the sweep stops the moment
  `n − 1` edges are accepted, so dense graphs never scan their heavy tail.
- **C-speed parsing** — the input format is plain decimal numbers separated by
  single spaces and LFs, so translating separators to commas turns the file
  into a JSON array of integers that CPython's C JSON scanner parses about
  twice as fast as `map(int, data.split())`, with a plain-parse fallback.
- **Index sort** — sorting edge indices by weight keeps key extraction and
  comparisons in C and builds no per-edge tuples or shifted big integers;
  it beat tuple-edge and packed-integer variants on dense, repeated-weight,
  chain, and disconnected benchmark shapes.
- **Header shortcuts** — `n = 1` and `m < n − 1` are settled from the first
  line without parsing the edge list.

Verified against all seven public examples (including the 17,600-vertex
practice case) and cross-checked against an independent Prim implementation
on hundreds of random graphs with loops, repeated edges, zero weights, and
weights near 2^62.

## License

MIT — see [LICENSE](LICENSE).
