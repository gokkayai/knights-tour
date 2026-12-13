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
