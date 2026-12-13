from dataclasses import dataclass, field
from enum import StrEnum

from .board import Square


class Status(StrEnum):
    SOLVED = "SOLVED"
    EXHAUSTED = "EXHAUSTED"
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"
    INVALID_INPUT = "INVALID_INPUT"


@dataclass
class Metrics:
    nodes: int = 0
    backtracks: int = 0
    candidates: int = 0
    degree_evaluations: int = 0
    ties: int = 0
    branching: int = 0
    discarded: int = 0
    alternative_ties: int = 0
    retained: int = 0
    decisions: int = 0
    max_depth: int = 0
    elapsed_ns: int = 0

    @property
    def mean_retained(self) -> float:
        return self.retained / self.decisions if self.decisions else 0.0

    @property
    def max_path_length(self) -> int:
        return self.max_depth


@dataclass
class Result:
    status: Status
    metrics: Metrics = field(default_factory=Metrics)
    path: list[Square] = field(default_factory=list)
