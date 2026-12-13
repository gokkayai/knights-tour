import pytest

from knights_tour.board import Board
from knights_tour.metrics import Status
from knights_tour.solvers import ALGORITHMS, solve
from knights_tour.validation import knight_move, parity_possible, valid_tour


@pytest.mark.parametrize("rows,cols", [(1, 1), (2, 3), (3, 4), (3, 7), (4, 5), (5, 5),
                                       (5, 6), (6, 6), (6, 8), (8, 8), (8, 10), (7, 3)])
def test_rectangle(rows, cols):
    start = rows - 1, cols - 1
    graph = Board(rows, cols).neighbours
    for s, edges in graph.items():
        assert set(edges) == {t for t in graph if knight_move(s, t)}
    for algo in ALGORITHMS:
        result = solve(rows, start, cols=cols, algorithm=algo, node_limit=1000)
        assert result.status != Status.INVALID_INPUT
        assert valid_tour(rows, start, result.path, cols=cols) == (result.status == Status.SOLVED)


def test_bounds_and_parity():
    assert solve(3, cols=0).status == Status.INVALID_INPUT
    assert solve(3, (3, 1), cols=7).status == Status.INVALID_INPUT
    assert solve(3, (0, 7), cols=7).status == Status.INVALID_INPUT
    assert not parity_possible(3, 7, (0, 1))
    assert solve(3, (0, 1), cols=7).metrics.nodes > 0
    assert parity_possible(2, 3, (0, 1))
    assert solve(2, (0, 1), cols=3).status == Status.EXHAUSTED


def test_restriction_loses_a_tour():
    start = (0, 3)
    rwb, full = [solve(3, start, cols=8, algorithm=a) for a in ("rwb", "full")]
    assert rwb.status == Status.EXHAUSTED and rwb.metrics.nodes == 210
    assert full.metrics.nodes == 5960 and valid_tour(3, start, full.path, cols=8)
    assert not valid_tour(8, start, full.path, cols=3)
    board = Board(3, 8)
    for square in full.path[:3]:
        board.visit(square)
    assert board.degree(full.path[3]) == 3 > min(map(board.degree, board.candidates()))
