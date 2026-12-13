"""Depth-first traversal. One iterator per active square stores pending siblings."""

from collections.abc import Iterator
from math import isfinite
from random import Random
from time import perf_counter_ns

from ..board import Board, Square
from ..metrics import Metrics, Result, Status
from ..validation import valid_tour

from .heuristics import greedy

ALGORITHMS = ("dfs", "greedy")


def solve(rows: int, start: Square = (0, 0), *, algorithm: str = "dfs", seed: int | None = None,
          node_limit: int | None = 10_000, time_limit: float | None = None) -> Result:
    """Search with optional limits on entered nodes and seconds."""
    if (algorithm not in ALGORITHMS
            or seed is not None and type(seed) is not int
            or node_limit is not None and (type(node_limit) is not int or node_limit < 1)
            or time_limit is not None and (type(time_limit) not in (int, float)
                                           or not isfinite(time_limit) or time_limit <= 0)):
        return Result(Status.INVALID_INPUT)
    try:
        board = Board(rows)
    except ValueError:
        return Result(Status.INVALID_INPUT)
    if not board.contains(start):
        return Result(Status.INVALID_INPUT)

    metrics = Metrics()
    rng = Random(seed) if seed is not None else None
    began = perf_counter_ns()
    deadline = None if time_limit is None else began + time_limit * 1e9
    status = _search(board, start, metrics, node_limit, deadline, algorithm, rng)
    metrics.elapsed_ns = perf_counter_ns() - began
    if status == Status.SOLVED:
        if not valid_tour(rows, start, board.path):
            raise RuntimeError("Search returned an invalid tour")
        return Result(status, metrics, board.path)
    return Result(status, metrics)


def _search(board: Board, start: Square, metrics: Metrics,
            node_limit: int | None, deadline: float | None,
            algorithm: str = "dfs", rng: Random | None = None) -> Status:
    stack: list[Iterator[Square]] = [iter([start])]
    while stack:
        if deadline is not None and perf_counter_ns() >= deadline:
            return Status.BUDGET_EXCEEDED
        square = next(stack[-1], None)
        if square is None:
            stack.pop()
            if board.path:
                board.undo()
                metrics.backtracks += 1
            continue
        if node_limit is not None and metrics.nodes >= node_limit:
            return Status.BUDGET_EXCEEDED

        board.visit(square)
        metrics.nodes += 1
        metrics.max_depth = max(metrics.max_depth, len(board.path))
        if len(board.path) == len(board.neighbours):
            return Status.SOLVED
        candidates = board.candidates()
        metrics.candidates += len(candidates)
        if algorithm == "greedy":
            if not candidates:
                return Status.EXHAUSTED
            candidates = greedy(board, candidates, metrics, rng)
        stack.append(iter(candidates))
    return Status.EXHAUSTED
