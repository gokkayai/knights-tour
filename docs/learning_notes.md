# Learning notes

## From chessboard to graph

Draw a dot for every square and connect any pair a knight can travel between.
The picture may have crossing edges. A crossing is irrelevant because the
knight lands only at an endpoint. Reversing any move is legal, making the
graph undirected. In the program a dot is a pair of integers. A dictionary
maps the pair to its neighbours.

Visiting every vertex exactly once defines a Hamiltonian path. By contrast,
an Euler trail concerns using every *edge*. Here the knight will leave many
edges unused. The problem also differs from finding a shortest route between
two squares. We know the length of every successful tour in advance.
For N vertices it has N visits and N−1 moves. We do not know their order.

## Try a decision by hand

On 3×8, visit (0,3), (1,1), (2,3) in order. From (2,3), (1,1) would
be legal on an empty board but has already been used. For each remaining
choice count its unvisited neighbours.

```python
from knights_tour.board import Board

board = Board(3, 8)
for square in [(0, 3), (1, 1), (2, 3)]:
    board.visit(square)
print(board)
print([(s, board.degree(s)) for s in board.candidates()])
```

The scores are 3 for (0,2), 3 for (0,4) and 2 for (1,5).
The current square is already visited. A candidate has no self-loop,
so its own membership in the unvisited set cannot inflate its score.
This is one step of lookahead. It says nothing about whether the remaining
graph can still be covered by one path.

Greedy and restricted search must choose (1,5). Full ordered DFS tries it
first but remembers both alternatives. Run the visualizer from the same
start and inspect the fourth square in the full solution. It is (0,2).
Choosing a constrained square first often keeps options open elsewhere,
yet the local count here conceals a global obstruction.

## Reading the stack

A recursive call would remember the current square, which children it
plans to try and where to resume its loop. DFS follows one child to
completion before considering its sibling. Imagine pausing every parent
call mid-loop. The resulting chain of paused calls is the call stack.

In [_search](../src/knights_tour/solvers/__init__.py) a list of iterators
holds those loops explicitly. This avoids depending on Python’s recursion
limit. There is one extra iterator for the start. At the top of a traversal
step, board.path contains the active chain, and board.visited contains
exactly its members. An exhausted iterator gets popped. The corresponding
square is removed from both structures. Because all deeper visits have
already been undone, the parent can reuse the candidate order it computed
earlier. That restoration is the key invariant.

A global visited set that never removed squares would lose valid paths.
Two prefixes can end at the same vertex with different unvisited sets.
Even when the same square appears many times across the search, it
appears at most once in the current path. That is why a 25-square tour
can take 40 node visits and 15 backtracks.

## What changes between strategies?

- Baseline DFS keeps every unvisited neighbour in a fixed order.
- Greedy takes one minimum. Its first premature trap ends the run.
- RWB retains the whole minimum group. If two choices have degree 2
  and another has degree 3, it can revisit the degree-2 decision but
  it can never take the degree-3 choice at that prefix.
- Full search sorts all children by degree. Each remains reachable.
  Every valid tour is a sequence of available choices, which proves
  completeness if the algorithm can finish exploring.

A degree of zero deserves special care. The last square in a valid tour
necessarily has no onward move. RWB always keeps a minimum of zero.
If squares remain after visiting it, that branch fails. Skipping zero,
injecting an extra tie rule or switching to full search after failure
would change the question being measured.

## Costs and evidence

At most eight moves come out of any square. Even scoring eight candidates
checks at most 64 neighbours. Thus the amount of work per node is bounded
independently of board size. Sorting contributes a real constant cost.
Multiply by at most N visited squares for greedy, or sum a tree with up to
eight children per level for a loose exponential bound on backtracking.
The active path needs only linear storage because DFS releases failed
subtrees. A complete log could be exponentially larger, which motivates
a separate finite event limit.

A successful path is a certificate you can check in linear expected time.
The validator recomputes move distances, checks bounds and the start,
and requires N distinct squares. This avoids trusting the same code that
generated the moves. A failed search is harder to interpret. On 3×8
from (0,3), RWB explored its entire restricted tree and still missed a
tour. A budget interruption leaves open even the possibility of another
allowed branch.

## Reading the measurements

Start with [the matched cases](../results/rwb_full.csv). Pick a row
and look at both statuses before comparing the visit counts. A negative
nodes_delta means RWB used fewer nodes. If RWB exhausted early and full
solved, the saving came with a lost solution. If both solved, comparing
effort answers a different question. Reporting only successes changes
the group of starts for each algorithm.

A median is the middle observation. Q1 and Q3 delimit the middle half.
Full search used a median of 100 nodes in the main study while Q3 was
10,000. That upper quartile is also the cap. The data cannot tell us
how far those interrupted searches were from a solution. Likewise, a
run that reached 24 of 25 squares may still have no legal extension.

For a small exercise, use the same start and change only the cap. On
5×5 from (0,2), try 39 and 40 nodes for RWB. Predict the status before
running it. Now move the limit back to 39 and add a time allowance.
A second limit cannot grant an extra node. To study random tie order,
change the seed while keeping the cap fixed. Repeating an identical
deterministic run measures timing noise without creating a new puzzle.
