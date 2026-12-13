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
    if len(scores) >= 2 and scores[0][0] == scores[1][0]:
        metrics.ties += 1
    return scores


def greedy(scores: list[tuple[int, Square]]) -> list[Square]:
    return [scores[0][1]]


def restricted(scores: list[tuple[int, Square]], metrics: Metrics) -> list[Square]:
    minimum = scores[0][0]
    kept = [square for degree, square in scores if degree == minimum]
    metrics.discarded += len(scores) - len(kept)
    return kept
