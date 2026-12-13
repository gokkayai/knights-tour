# Knight graphs

Each zero-based (row, column) is a vertex. Join two vertices when their
absolute coordinate differences are 1 and 2 in either order. Negating
an offset gives the reverse move, so the graph is undirected. Its maximum
degree is eight. Board stores adjacency lists in lexicographic offset order.
The first visit selects the start. Undo removes exactly the most recent visit.

At vertex v with unvisited set U, the candidates are C = N(v) ∩ U.
Each u in C has onward degree |N(u) ∩ U|. A complete walk without repeats
is a Hamiltonian path. No final edge back to the start is required.
The validator checks endpoints' move distances, bounds, length, start and
uniqueness. N distinct in-bounds visits cover all N squares.

## DFS and measurement

An explicit stack implements recursive DFS. Each frame resumes its iterator
after a failed child. The initial singleton iterator admits the start. DFS
keeps every candidate in fixed offset order without pruning. A node is a
visit, including the root and repeated visits in different branches. A
backtrack is one failed visit undone (including the root on exhaustion).
An interrupted search abandons its private state without counting cleanup.
Candidates counts all legal unvisited children generated before selection.
Maximum depth counts squares including the start, hence equals maximum path
length in vertices. Elapsed nanoseconds run from traversal setup through
termination, excluding graph creation, input checks and solution validation.

SOLVED returns a validated path. INVALID_INPUT rejects bad configuration.
BUDGET_EXCEEDED means another visit would exceed the node allowance or
the monotonic deadline was reached at a traversal step. EXHAUSTED means
all permitted branches failed. Only complete search can infer impossibility
from exhaustion. Limits default to 10,000 nodes with no time cap. Use None
to disable a limit and avoid uncapped DFS on large boards.

For N squares, each path has at most N levels with at most eight choices
per level. O(8^N) is a loose time bound. Visited squares usually reduce
branching and finding a first solution can end traversal early. Adjacency,
stack, path and visited set take O(N) space assuming constant-time set access.

## Greedy Warnsdorff

Score every candidate once (one degree evaluation), then take only the
first minimum. Stable sorting preserves offset order. With an integer seed,
a local pseudorandom shuffle before sorting randomizes only the relative
order of equal scores in the result. Baseline DFS ignores the seed.
Greedy stops at its first trap without undoing visits. Each of at most
N steps scores and sorts at most eight moves, so time and space are O(N).
A local minimum need not lead to a solution. Even equal degrees can lead
to different outcomes, and greedy cannot revisit the decision.

## Restricted Warnsdorff backtracking (RWB)

This descriptive label makes no priority claim. Keep the entire first
degree group, including zero. The stack can try a sibling only from that
group, even when every retained branch fails. This deletes paths and loses
the completeness guarantee. A zero can finish a tour or immediately trap it.
No further lookahead or fallback occurs.

A decision has at least one candidate. Retained counts children kept over
all decisions, so its mean divides by decisions (zero when absent). Branching
counts decisions retaining multiple choices. Ties count scored decisions
with multiple minima. Discarded counts higher degrees removed by RWB.
Alternative ties count visits after the first child of an RWB decision.
Baseline does no scoring, so its tie count is zero by convention.

Screening every parity-compatible start on square sizes 5 through 10 with
fixed ties and a 20,000-node RWB cap on greedy failures found a recovery
on 5×5 from (0,2). RWB solved in 40 visits with 15 undos. No restricted
exhaustion on those screened greedy failures supplied a second counterexample.
The rectangular screen below found the missing counterexample.

## Full Warnsdorff-guided DFS

Retain every scored child, ordered by increasing degree. The first path
matches greedy for identical ties. After failure even a larger degree can
be tried. Every legal simple path from the start is represented by successive
choices. Trying every child recursively therefore finds any existing tour
given enough time and nodes. Reordering cannot invalidate this argument.

| Key | Order | Retained children | Backtracking | Complete without caps | Time upper bound | Space |
|---|---|---|---|---|---|---|
| dfs | Offset | All | All siblings | Yes | O(8^N) | O(N) |
| greedy | Degree | First minimum | None | No | O(N) | O(N) |
| rwb | Degree | Every minimum | Minimum ties | No | O(8^N) | O(N) |
| full | Degree | All | All siblings | Yes | O(8^N) | O(N) |

These are worst-case upper bounds for the implementations, with bounded
degree. RWB may branch repeatedly even though it removes candidates.

## Rectangles and colour

Use `solve(3, (0, 3), cols=8, algorithm="full")` for three rows and eight
columns. Omit cols for a square. Every move changes the parity of row + column,
so the graph is bipartite. On even area the two colour classes have equal
size and the ends must be opposite colours. On odd area both dimensions
are odd. Even sums outnumber odd sums by one, so both endpoints must have
even sums. Passing this check does not imply existence (consider 2×3).
The solvers never call parity_possible.

On 3×8 from (0,3), RWB exhausts after 210 visits and reaches depth 22.
Full ordered DFS solves in 5,960 visits. After (0,3), (1,1), (2,3) the
solution uses (0,2) with degree 3. RWB allows only (1,5) with degree 2
there. This regression case demonstrates actual loss of completeness.
