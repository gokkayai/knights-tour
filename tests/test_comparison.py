from dataclasses import asdict

import pytest

from knights_tour.board import Board
from knights_tour.events import Recorder
from knights_tour.metrics import Status
from knights_tour.solvers import ALGORITHMS, solve
from knights_tour.validation import valid_tour


@pytest.mark.parametrize("size", range(1, 5))
def test_complete_agreement(size):
    for start in Board(size).neighbours:
        baseline, full = [solve(size, start, algorithm=a, node_limit=None) for a in ("dfs", "full")]
        assert baseline.status == full.status != Status.BUDGET_EXCEEDED
        assert baseline.metrics.nodes == full.metrics.nodes
        assert full.metrics.retained == full.metrics.candidates
        assert full.metrics.discarded == 0


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_all_solvers(algorithm):
    for n in (1, 5, 6, 8):
        result = solve(n, algorithm=algorithm, node_limit=100_000)
        if result.status == Status.SOLVED:
            assert valid_tour(n, (0, 0), result.path)
        else:
            assert n > 5 and not result.path


def test_ordered_dfs_explores_nonminimal_children():
    rwb, full = [solve(4, algorithm=a) for a in ("rwb", "full")]
    assert rwb.status == full.status == Status.EXHAUSTED
    assert full.metrics.nodes > rwb.metrics.nodes


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_tracing_preserves_search(algorithm):
    trace = Recorder(1)
    options = dict(rows=3, cols=8, start=(0, 3), algorithm=algorithm, seed=23)
    plain = solve(**options)
    recorded = solve(**options, recorder=trace)
    assert recorded.status == plain.status and recorded.path == plain.path
    assert trace.truncated and len(trace.events) == 1
    for field, value in asdict(plain.metrics).items():
        if field != "elapsed_ns":
            assert getattr(recorded.metrics, field) == value
