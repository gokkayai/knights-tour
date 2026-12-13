# Restricted Backtracking in Heuristic-Guided Hamiltonian Path Search
## An experimental study of the Knight’s Tour problem

### Abstract

Can a solver spend its backtracking budget more effectively by trying only
moves tied for the smallest onward degree? Restricted Warnsdorff backtracking
(RWB) achieved the highest success rate of the four strategies in the main
benchmark. With 10,000 visits per search across ten boards, RWB solved
352 of 458 starts (76.9%), ahead of full degree-ordered DFS by 37 starts
(8.1 percentage points). Greedy search solved 282 and fixed-order DFS 16.
The advantage depended on the board mix and cap.
On five boards, full search overtook RWB as the allowance increased. A
3×8 counterexample shows precisely how the restriction can remove every
solution. The data support a trade-off between early success and completeness.

### Introduction and research question

A knight can easily reach a long path that strands one unvisited square.
Trying a different last move may be cheap. Discovering that a decision near
the start was responsible can require exploring a large subtree. The question
is how restricting backtracking to equally ranked minimum-degree candidates
affects work and success when searching for a Hamiltonian path. We seek the
first valid tour from a specified start, with no constraint on the final
square. A path that happens to end near its start is acceptable.

### Background and related work

[Pohl (1967)](https://users.soe.ucsc.edu/~pohl/Spring04/warns.pdf)
connects Warnsdorff’s heuristic to Hamilton paths and examines ties.
His historical formulation qualifies the zero case. We explicitly include
zero as the minimum whenever present, even if the next move ends the search
prematurely. [Marateck (2008)](https://arxiv.org/abs/0803.4321) investigates
fixed move permutations on 8×8. Our seed experiment reshuffles at each
decision. A [web account of closed tours](https://knightstour.in/warnsdorff/)
also describes branching on all tied minima. RWB is a descriptive label
here. We make no claim of priority.

The preference for constrained squares resembles fail-first reasoning
in [constraint search](https://www.sciencedirect.com/science/article/pii/000437028090051X).
There is an important distinction. Minimum remaining values chooses a
variable with a small domain. Here the next path position is already
fixed and we rank possible **values** by the freedom available after moving.
We do no constraint propagation.

### Mathematical formulation

Let G = (V,E) be the undirected knight graph with N = rows × columns
vertices. Vertices are adjacent when their absolute coordinate differences
are 1 and 2 in either order. For the last vertex v of the current path
and the unvisited vertices U, define

- C(v) = N(v) ∩ U, the candidates.
- d_U(x) = |N(x) ∩ U|, the onward degree.
- B(v) = {x ∈ C(v) with minimum d_U(x)}, or the empty set if C(v) is empty.

Every move changes square colour. For odd area, both endpoints must lie in
the larger colour class, whose row and column sum is even. For even area,
the endpoints must have different colours. These conditions alone cannot
guarantee a tour. For example, 2×3 has isolated vertices.

### Algorithms and pseudocode

All strategies share the graph, candidate generator, stop conditions and
counter definitions. The order of offsets is lexicographic. A local seeded
shuffle before stable sorting optionally randomizes ties. The following
recursive notation describes the explicit stack in [the solver](../src/knights_tour/solvers/__init__.py).

```text
search(v):
    if no budget for another visit: return LIMIT
    visit v
    if path length = N: return SOLVED
    children = legal unvisited neighbours in fixed order
    if strategy uses degrees and children is nonempty:
        stably order by increasing onward degree, resolving ties as configured
        greedy: keep just the first
        RWB: keep the entire first degree group
        full: keep all groups
    for each retained child:
        outcome = search(child)
        if outcome is SOLVED or LIMIT: return outcome
        if greedy: return EXHAUSTED
    if not greedy: undo v
    return EXHAUSTED
```

Baseline DFS skips scoring entirely. A zero-degree choice still gets
visited. The length check precedes the dead-end check. The implementation
also checks the optional time deadline when resuming an iterator.

### Correctness and completeness

Inductively, each visit extends a simple legal path by an unvisited neighbour.
Undo restores the exact earlier path and visited set. A path of N distinct
in-bounds squares therefore covers the board. A second implementation
checks each certificate using coordinate differences, independently of
the adjacency lists. Each descent increases depth and the finite branching
factor guarantees termination without limits.

Every valid path begins with one of the baseline or full solver's children.
Induction on the remaining length shows that trying all children must find
one if it exists. Sorting changes when a subtree is reached. Removing a
child can remove the only extension. Greedy removes even tied alternatives.
The failures below demonstrate both losses. Exhaustion establishes
impossibility only for a complete traversal. A limit establishes none.

### Computational complexity

Graph construction, the visited set and the path use O(N) space. A frame
stores up to eight choices and at most N frames are active. Scanning each
candidate's neighbours and sorting a bounded list cost O(1) per node
under the usual expected constant-time set model. Greedy takes O(N) time.
An upper bound of O(8^N) for all three backtracking strategies follows
by summing levels of a depth-N tree. This loose bound ignores visited
squares and early termination. It describes these implementations, without
establishing a lower bound for solving knight tours. A visit cap L bounds
the traversal by O(L) after graph creation. Recording adds O(event limit)
space when enabled.

### Experimental methodology

The [plan](research_plan.md) preceded implementation. The [pilot](../results/pilot/)
took 0.72 seconds for 108 attempts, including process startup and output.
The [study driver](../experiments/study.py) then ran serially on an AMD
Ryzen 7 5700U under Linux with Python 3.14.10. Each directory archives
the configuration, dependencies and measured solver revision `8c5c664`.
There were 11,361 attempts including the pilot, repeats and secondary
studies. The main unit is a board and start, never a timing repeat.

The main comparison covers all starts on 3×8, 4×6, 5×5, 3×12, 4×9,
6×6, 7×7, 4×16, 8×8 and 10×10. We pair by start, rotate algorithm order,
use fixed ties and allow 10,000 node visits per solver. Each case contributes
one outcome and the median of three search times. The analysis checks
that status, visits and undos agree across repeats. The monotonic timer
excludes graph construction, validation, visualization, HTTP and file I/O.
A node is one entered path prefix including the start. Undoing a failed
visit counts as one backtrack. A cap hit records work to interruption.
No parity check prunes the search. All reported solutions passed validation.

Secondary comparisons use all 173 starts on 3×8, 4×6, 5×5, 6×6 and 8×8.
They vary the node cap, tie order or wall deadline separately. Random
seeds are paired across heuristic solvers. The same seed gives a shared
sequence of random choices until search histories diverge. Statistics are
descriptive. Quartile intervals below give Q1–Q3 across cases.

### Results

#### A. Common budget

| Strategy | Solved / 458 | Cap hits | Median ms [Q1–Q3] | Median visits [Q1–Q3] | Median undos [Q1–Q3] |
|---|---:|---:|---:|---:|---:|
| DFS | 16 (3.5%) | 96.5% | 17.107 [16.939–17.274] | 10,000 [10,000–10,000] | 9,957.5 [9,925–9,975] |
| Greedy | 282 (61.6%) | 0% | 0.164 [0.103–0.263] | 42 [28–64] | 0 [0–0] |
| RWB | 352 (76.9%) | 8.3% | 0.371 [0.200–0.770] | 100 [49–225] | 0 [0–198.5] |
| Full | 315 (68.8%) | 31.2% | 0.449 [0.232–26.969] | 100 [64–10,000] | 0 [0–9,944.75] |

[All attempts](../results/overall.csv) include 36 colour-incompatible starts.
Excluding them leaves the same solution totals out of 422. RWB exhausted
68 times and hit its cap 38 times. The median within-case range across
three timings was 0.081 ms for DFS, 0.007 for greedy, 0.009 for RWB
and 0.009 for full search ([timing](../results/timing.csv)).

[Conditional on success](../results/success_only.csv), median visits were
1,652.5, 64, 64 and 64 respectively, with median runtimes of 2.753,
0.259, 0.274 and 0.264 ms. These are different subsets. In particular,
restricting DFS to its successes removes 442 capped runs.

![Distribution of node counts including capped runs](../results/figures/nodes.png)
![Backtrack distribution](../results/figures/backtracks.png)

#### B. Does starting near the centre help?

Among parity-compatible square starts, greedy solved 20/20 corners,
79/84 other edge squares, 113/120 noncentral interior squares and 13/14
centres. Centre means the middle square or middle four. RWB solved every
one of these 238 starts. Full solved 20, 84, 117 and 13 respectively.
The [zone counts](../results/locations_by_board.csv) offer no consistent
central advantage. The small central group and varying board composition
limit comparisons. Colour compatibility also rules out 24 starts on 7×7
and 12 on 5×5 before local geometry is considered.

![Coverage and failures across 8×8](../results/figures/starts-8x8.png)

#### C. Geometry

At area 36, RWB solved all starts on 3×12 and 6×6 but only 18/36 on
4×9. Full solved 26, 36 and 9 respectively. At area 64, RWB solved
30/64 on 4×16 and 64/64 on 8×8. Greedy solved 14 and 61. The pattern
depends on dimensions and policy. A simple rule that narrower boards are
always harder fails even within area 36. The [board results](../results/boards.csv)
also show how concentrated RWB’s overall lead was. Its margins over full
DFS on 3×12, 4×9 and 4×16 were 10, 9 and 16 starts respectively. Together
these boards contributed 35 of the 37 additional successes.

![Median runtimes by shape](../results/figures/runtime.png)

#### D. Restricted versus full backtracking

RWB recovered [70 of 176 greedy failures](../results/greedy_rwb.csv)
and retained every greedy success. Across the 458 distinct RWB runs,
the solver discarded 396,489 of 1,019,441 generated candidates and
entered 107,307 alternative tied branches. Those totals weight long
searches heavily. The median start had 18 ties and required no alternative
branch. The median of per-start mean retained set sizes was 1.22.

In the [paired comparison](../results/rwb_full.csv)
311 starts yielded two solutions, 41 only RWB, four only full and 102
neither. All four full-only successes were on 3×8. Across all attempts
RWB used fewer visits on 135 starts, the same count on 320 and more on
three. Lower work includes early failure.

On the [311 shared successes](../results/rwb_full_both.csv), the corresponding
counts were 26, 282 and three. Both medians were 64 visits. Median
runtime was 0.273 ms for RWB and 0.264 ms for full search. The median
paired difference was +0.009 ms for RWB. Thus, lower overall median
runtime for RWB coexists with a small typical overhead on common successes.

![Paired visits and solution status](../results/figures/paired.png)

| Visits allowed on the same 173 starts | RWB solutions | Full solutions |
|---:|---:|---:|
| 1,000 | 143 | 133 |
| 10,000 | 143 | 144 |
| 100,000 | 143 | 147 |

RWB already finished every permitted search at 1,000 visits on this
subset. The [budget sweep](../results/budgets.csv) reverses the relative
ranking. On [3×8 alone](../results/deep/runs.csv), one million visits
sufficed to finish both searches from all starts. Full solved 22/24 and
proved impossibility from (1,2) and (1,5). RWB solved 18/24.

![Solution fractions versus budget](../results/figures/budgets.png)

The [10 ms experiment](../results/wall_attempts.csv) included a safety
cap of one million nodes. Across 519 timing attempts per algorithm
(three per start), the success fractions were 7.5%, 74.6%, 82.7% and
79.8% in table order. These are repeated measurements on 173 cases.
The relative cost of scoring is visible when DFS and full both spend
10,000 visits. Their per-node work differs, so node counts alone do
not determine time.

#### E. Tie sensitivity

At 10,000 visits the [five seeds](../results/seeds.csv) 11, 23, 37,
53 and 71 gave greedy 122–132 successes against 129 fixed. RWB stayed
at 143. Full reached 145–147 against 144 fixed. Across seeds, median
times ranged from 0.155 to 0.156 ms for greedy, 0.226 to 0.235 for
RWB and 0.156 to 0.160 for full. Fixed medians were 0.136, 0.201 and
0.135 ms. The randomized runs include shuffle overhead. Seed variation
is separate from repeated timing noise.

### Discussion

H1 receives support. Full DFS used fewer visits than baseline on 313
starts, more on one and the same on 144. Among the 16 joint successes
it used fewer on 14. Ties at the cap obscure how much work remains.
H2 is supported by observed greedy recoveries. H3 holds for a subset,
with limited typical gains among joint successes. The restriction
can move effort to an earlier tie instead of spending the remaining
budget inside a subtree of higher-degree moves. Conversely, an early return can
mean every solution was removed. H4 is consistent with the geometry
and location results. Neither the central-start intuition nor a universal
speed advantage is supported.

### Counterexamples and failure cases

- **5×5 from (0,2).** Greedy stops at 17 squares. RWB reaches all 25 in
  40 visits with 15 undos. Full takes 1,734 visits. Baseline reaches
  24 squares but hits its limit. High coverage does not certify success.
- **3×8 from (0,3).** RWB exhausts 210 visits with depth 22. Full
  solves in 5,960. After (0,3), (1,1), (2,3), the full solution uses
  (0,2) of degree 3. RWB retains only (1,5) of degree 2. Exhaustion
  over all restricted prefixes, combined with a validated full solution,
  establishes the counterexample. Both cases have executable regression tests.

![Narrow board coverage](../results/figures/starts-3x8.png)

### Limitations and future work

This is a finite collection of boards with dependent, often symmetric
starts. Large boards contribute more observations. The budget and seed
sweeps use a smaller matrix, and five seeds sample few tie orders.
Wall times reflect one processor, interpreter and load. A capped run
cannot estimate unrestricted time to solution. The experiment neither
counts all tours nor covers closed tours. Future studies could vary the
number of retained degree groups, stratify narrow boards by connectivity,
and compare per-decision shuffles with fixed random permutations.

### Conclusion

Tied alternatives can recover a failed greedy path at modest cost. The
restriction can also spend less work precisely because it has discarded
the solution. Use full DFS when an exhaustive negative answer matters,
and evaluate bounded policies on the intended board mix and budget.

### References

1. Ira Pohl (1967). [A Method for Finding Hamilton Paths and Knight’s Tours](https://users.soe.ucsc.edu/~pohl/Spring04/warns.pdf). Communications of the ACM 10(7).
2. Samuel L. Marateck (2008). [How good is the Warnsdorff’s knight’s tour heuristic?](https://arxiv.org/abs/0803.4321). arXiv preprint 0803.4321.
3. Haralick and Elliott (1980). [Increasing tree search efficiency for constraint satisfaction problems](https://www.sciencedirect.com/science/article/pii/000437028090051X). Artificial Intelligence 14.
4. UC Berkeley CS 188. [Solving constraint satisfaction problems](https://inst.eecs.berkeley.edu/~cs188/textbook/csp/solving.html) and [Ordering](https://inst.eecs.berkeley.edu/~cs188/textbook/csp/ordering.html). Online course text.
5. Knight’s Tour & Other Problems. [Exhaustive Analysis of Warnsdorff’s Rule for Closed Tours](https://knightstour.in/warnsdorff/). Online account, cited as related practice.
