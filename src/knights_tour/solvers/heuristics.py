from random import Random

from ..board import Board, Square
from ..metrics import Metrics


def ranked(board: Board, candidates: list[Square], metrics: Metrics,
           rng: Random | None) -> list[tuple[int, Square]]:
    """Stable sorting preserves the chosen order within equal degrees."""
    scores = [(board.degree(s), s) for s in candidates]
    metrics.degree_evaluations += len(scores)
    if rng is not None:
        rng.shuffle(scores)
    scores.sort(key=lambda pair: pair[0])
    return scores


def greedy(board: Board, candidates: list[Square], metrics: Metrics,
           rng: Random | None) -> list[Square]:
    return [ranked(board, candidates, metrics, rng)[0][1]]
