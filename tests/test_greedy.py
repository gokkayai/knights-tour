import pytest

from knights_tour.board import Board
from knights_tour.metrics import Status
from knights_tour.solvers import solve
from knights_tour.validation import valid_tour


@pytest.mark.parametrize("seed", [None, 3, 42])
def test_greedy(seed):
    result = solve(8, algorithm="greedy", seed=seed)
    assert result.path == solve(8, algorithm="greedy", seed=seed).path
    assert result.metrics.backtracks == 0
    assert result.metrics.candidates == result.metrics.degree_evaluations
    if seed is None:
        assert result.status == Status.SOLVED
        assert result.path[1] == (1, 2)
    if result.status == Status.SOLVED:
        assert valid_tour(8, (0, 0), result.path)
        board = Board(8)
        for square in result.path:
            if board.path:
                assert board.degree(square) == min(map(board.degree, board.candidates()))
            board.visit(square)


def test_trapped():
    result = solve(3, algorithm="greedy")
    assert result.status == Status.EXHAUSTED
    assert result.metrics.nodes == 8 and result.metrics.backtracks == 0
    assert not result.path
