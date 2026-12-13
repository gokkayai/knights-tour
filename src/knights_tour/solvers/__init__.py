"""Depth-first traversal. One iterator per active square stores pending siblings."""

from collections.abc import Iterator
from math import isfinite
from random import Random
from time import perf_counter_ns

from ..board import Board, Square
from ..events import Recorder
from ..metrics import Metrics, Result, Status
from ..validation import valid_tour
from .heuristics import greedy, ranked, restricted

ALGORITHMS = ("dfs", "greedy", "rwb", "full")


def solve(rows: int, start: Square = (0, 0), *, cols: int | None = None,
          algorithm: str = "dfs", seed: int | None = None,
          node_limit: int | None = 10_000, time_limit: float | None = None,
          recorder: Recorder | None = None) -> Result:
    """Search with optional limits on entered nodes and seconds."""
    if (algorithm not in ALGORITHMS
            or seed is not None and type(seed) is not int
            or node_limit is not None and (type(node_limit) is not int or node_limit < 1)
            or time_limit is not None and (type(time_limit) not in (int, float)
                                           or not isfinite(time_limit) or time_limit <= 0)):
        return Result(Status.INVALID_INPUT)
    try:
        board = Board(rows, cols)
    except ValueError:
        return Result(Status.INVALID_INPUT)
    if not board.contains(start):
        return Result(Status.INVALID_INPUT)

    metrics = Metrics()
    rng = Random(seed) if seed is not None else None
    began = perf_counter_ns()
    deadline = None if time_limit is None else began + time_limit * 1e9
    status = _search(board, start, metrics, node_limit, deadline, algorithm, rng, recorder)
    metrics.elapsed_ns = perf_counter_ns() - began
    if status == Status.SOLVED:
        if not valid_tour(rows, start, board.path, cols=cols):
            raise RuntimeError("Search returned an invalid tour")
        return Result(status, metrics, board.path)
    return Result(status, metrics)


def _search(board: Board, start: Square, metrics: Metrics,
            node_limit: int | None, deadline: float | None,
            algorithm: str = "dfs", rng: Random | None = None,
            recorder: Recorder | None = None) -> Status:
    stack: list[Iterator[tuple[int, Square]]] = [enumerate([start])]
    while stack:
        if deadline is not None and perf_counter_ns() >= deadline:
            return Status.BUDGET_EXCEEDED
        index, square = next(stack[-1], (0, None))
        if square is None:
            stack.pop()
            if board.path:
                if recorder and not recorder.truncated:
                    recorder.emit("BACKTRACK", square=board.path[-1])
                board.undo()
                metrics.backtracks += 1
            continue
        if node_limit is not None and metrics.nodes >= node_limit:
            return Status.BUDGET_EXCEEDED

        if index and algorithm == "rwb":
            metrics.alternative_ties += 1
        board.visit(square)
        if recorder and not recorder.truncated:
            recorder.emit("VISIT", square=square, branch=index)
        metrics.nodes += 1
        metrics.max_depth = max(metrics.max_depth, len(board.path))
        if len(board.path) == len(board.neighbours):
            if recorder:
                recorder.emit("SOLUTION")
            return Status.SOLVED
        candidates = board.candidates()
        metrics.candidates += len(candidates)
        if not candidates and recorder and not recorder.truncated:
            recorder.emit("DEAD_END")
        if not candidates and algorithm == "greedy":
            return Status.EXHAUSTED
        if candidates:
            if algorithm != "dfs":
                scores = ranked(board, candidates, metrics, rng)
                if algorithm == "greedy":
                    candidates = greedy(scores)
                elif algorithm == "rwb":
                    candidates = restricted(scores, metrics)
                elif algorithm == "full":
                    candidates = [s for _, s in scores]
            metrics.decisions += 1
            if recorder and not recorder.truncated:
                # DFS degrees are display annotations only, never used for search.
                if algorithm == "dfs":
                    scores = [(board.degree(s), s) for s in candidates]
                recorder.emit("EVALUATE_CANDIDATES", scores=scores, kept=candidates)
            metrics.retained += len(candidates)
            metrics.branching += int(len(candidates) > 1)
        stack.append(enumerate(candidates))
    return Status.EXHAUSTED
