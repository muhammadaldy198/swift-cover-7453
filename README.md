# Swift Cover

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/muhammadaldy198/swift-cover-7453/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/muhammadaldy198/swift-cover-7453/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for a whole batch of graphs,
in one compact pure-stdlib Python file. The hidden families are
bipartite forests, dense cores, medium and regular graphs,
planted covers, symmetric traps, sparse graphs and mixed
batches, so the solver is tuned per family rather than for one
average graph.

## How one graph is solved

Parsing is a real share of the budget at this scale. Edge lines
go through a byte-line table built once per process; a graph's
edge masks are folded with a C-level reduction over table
lookups, so duplicate and reversed edge lines cost one lookup
each and collapse automatically.

Before any search, the graph is shrunk:

- A C-level degree scan (`min(map(int.bit_count, adj))`) skips
  the whole reduction pass when every vertex already has
  degree at least three — regular, medium and dense cores,
  which dominate the hidden tests, never pay for a scan that
  can only confirm nothing reduces.
- Otherwise isolated vertices drop out, leaves settle at once
  (taking the leaf's neighbour is never worse), and degree-2
  vertices fold, or resolve directly inside a triangle.
- The remainder splits into connected components, each solved
  alone. Bipartite components skip search entirely: maximum
  matching plus König's theorem gives the exact size.
- Regular cores of 28 or more vertices are peeled and
  relabelled into a better search order (the threshold was
  lowered from 32 after measuring dense regular cores at
  28–31 vertices).

The hard core goes to a colour-bound maximum-clique style
branch and bound (BBMC) on the complement graph, seeded with
a greedy maximal independent set lower bound in both vertex
orderings. The colouring loop stores one `(bound, vertex)`
tuple per vertex instead of two parallel lists, halving the
append traffic in the hottest loop. Identical graphs inside a
batch are answered from a cache.

Input and output directories come from `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` with `/input` and `/output` fallbacks,
exactly as the grading harness hands them over.

## Measured

Twelve replica families of the hidden tests, in-process
median of 25, heavy jobs serialised: total dropped from about
139.8 ms (previous incumbent) to about 134.9 ms, with the
skip-reduction scan worth roughly 4% on its own and every
family at or below the incumbent. Rejected on measurement:
degree-ordered lower bounds (+1–4%), peeling every large
component (+15%), a lowbit-keyed adjacency dict (colouring
order flips and the search explodes), and byte-sliced
adjacency extraction (slower than shifting).

## Verification

- Thousands of random graphs up to 16 vertices, parallel
  edges included, against a brute-force oracle: zero mismatch.
- Grader-style run (`python3 -P -s`, working directory `/`)
  on the practice batch, output byte-identical to the
  incumbent.
- `python3 test_entry.py` checks known cover sizes of
  textbook families and the complement identity
  tau(G) + alpha(G) = n on random small graphs.

## Notes

The repository ships source only — no bytecode, no caches,
no lookup tables beyond the edge-line table built at runtime.

## Run

`python3 main.py` reads the batch and writes one cover size
per graph. No third-party packages; source only, no bytecode.
