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
