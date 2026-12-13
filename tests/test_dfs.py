import pytest

from knights_tour.board import Board
from knights_tour.metrics import Metrics, Status
from knights_tour.solvers import _search, solve
from knights_tour.validation import valid_tour


def test_exhaustion_restores_state():
    board = Board(3)
    m = Metrics()
    assert _search(board, (0, 0), m, None, None) == Status.EXHAUSTED
    assert not board.path and not board.visited
    assert (m.nodes, m.candidates, m.backtracks, m.max_depth) == (15, 14, 15, 8)
    assert solve(3, node_limit=15).status == Status.EXHAUSTED


def test_solution():
    for n in (1, 5):
        result = solve(n, node_limit=100_000)
        assert result.status == Status.SOLVED
        assert valid_tour(n, (0, 0), result.path)
        assert result.metrics.max_path_length == n * n
        assert result.metrics.elapsed_ns > 0


def test_budgets():
    result = solve(8, node_limit=7)
    assert result.status == Status.BUDGET_EXCEEDED
    assert result.metrics.nodes == 7 and not result.path
    assert solve(8, time_limit=1e-12).status == Status.BUDGET_EXCEEDED


@pytest.mark.parametrize("kwargs", [dict(rows=0), dict(rows=2, start=(1, 2)),
                                    dict(rows=2, algorithm="none"), dict(rows=1, node_limit=0),
                                    dict(rows=1, time_limit=float("nan"))])
def test_invalid(kwargs):
    assert solve(**kwargs).status == Status.INVALID_INPUT
