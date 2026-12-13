"""Check a certificate without trusting the solver's graph or visited set."""

from collections.abc import Sequence

from .board import Square


def knight_move(a: Square, b: Square) -> bool:
    return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]


def valid_tour(rows: int, start: Square, path: Sequence[Square]) -> bool:
    if type(rows) is not int or rows < 1 or len(path) != rows * rows or path[0] != start:
        return False
    for s in path:
        if (not isinstance(s, tuple) or len(s) != 2 or any(type(i) is not int for i in s)
                or not (0 <= s[0] < rows and 0 <= s[1] < rows)):
            return False
    return len(set(path)) == len(path) and all(knight_move(a, b) for a, b in zip(path, path[1:]))
