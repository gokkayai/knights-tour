from knights_tour.board import Board
from knights_tour.metrics import Metrics, Status
from knights_tour.solvers import _search, solve
from knights_tour.solvers.heuristics import restricted
from knights_tour.validation import valid_tour


def test_minimum_includes_zero():
    metrics = Metrics()
    scored = [(0, (0, 0)), (0, (2, 1)), (1, (1, 2))]
    assert restricted(scored, metrics) == [(0, 0), (2, 1)]
    assert metrics.discarded == 1


def test_recovery_after_greedy_trap(monkeypatch):
    start = (0, 2)
    assert solve(5, start, algorithm="greedy").status == Status.EXHAUSTED
    visit = Board.visit

    def check_visit(self, square):
        if self.path:
            assert self.degree(square) == min(map(self.degree, self.candidates()))
        visit(self, square)

    monkeypatch.setattr(Board, "visit", check_visit)
    result = solve(5, start, algorithm="rwb")
    assert result.path == solve(5, start, algorithm="rwb").path
    assert valid_tour(5, start, result.path)
    m = result.metrics
    assert m.nodes == 40 and m.alternative_ties > 0
    assert m.backtracks == 15 and m.branching == m.ties
    assert m.discarded > 0 and m.retained + m.discarded == m.candidates
    assert m.mean_retained > 1


def test_restricted_restores_state():
    board = Board(4)
    metrics = Metrics()
    assert _search(board, (0, 0), metrics, None, None, "rwb") == Status.EXHAUSTED
    assert not board.path and not board.visited
    assert metrics.nodes == metrics.backtracks
