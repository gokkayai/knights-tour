# Research plan

How does keeping only minimum-onward-degree ties affect the success and
cost of finding an open Hamiltonian path from a specified start?

## Hypotheses

1. H1. Degree-ordered full DFS generally visits fewer search nodes than baseline DFS.
2. H2. Restricted Warnsdorff backtracking (RWB) can recover some greedy failures.
3. H3. RWB may visit fewer nodes than full ordered search on some instances,
   at the cost of completeness.
4. H4. Board dimensions and start location may affect performance.

## Protocol

Pilot a bounded matrix before choosing its final size. Pair algorithms by board,
start, node cap and, for randomized ties, seed. Rotate solver order. Use all
starts on manageable boards, compare equal areas with different aspect ratios,
and separate colour-infeasible starts when comparing centre, interior, edge
and corner starts. Run a budget sweep and a separate randomized tie study.
Keep deterministic timing repeats separate from counts of distinct cases.

Report solved fractions, cap hits and exhaustion separately. Validate every
solution independently. Measure search alone with a monotonic clock. Record
nodes, backtracks, candidate counts, degree evaluations, ties, branching,
discarded candidates, alternative ties, depth and fraction reached. Compare
medians and quartiles for all attempts, successes and matched joint successes.
Measure runtime variation across repeats and use common wall-time limits
in a separate comparison. Retain failures. Only complete exhaustion by
a complete solver establishes impossibility. Treat capped measurements as
work observed up to the cap, never as uncensored time to a solution.

Save configurations, code revision, environment, outcomes and figure sources.
Treat examples found by targeted searches separately from frequency estimates.
