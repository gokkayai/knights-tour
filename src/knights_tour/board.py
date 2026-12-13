"""The knight graph and a reversible walk on it."""

Square = tuple[int, int]
OFFSETS = (
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
)


class Board:
    def __init__(self, rows: int, cols: int | None = None):
        cols = rows if cols is None else cols
        if any(type(n) is not int or n < 1 for n in (rows, cols)):
            raise ValueError("Expected a positive integer size")
        self.rows, self.cols = rows, cols
        self.path: list[Square] = []
        self.visited: set[Square] = set()
        self.neighbours = {
            (r, c): tuple((r + dr, c + dc) for dr, dc in OFFSETS
                          if self.contains((r + dr, c + dc)))
            for r in range(self.rows) for c in range(self.cols)
        }

    def contains(self, square: Square) -> bool:
        return (isinstance(square, tuple) and len(square) == 2
                and all(type(i) is int for i in square)
                and 0 <= square[0] < self.rows and 0 <= square[1] < self.cols)

    def visit(self, square: Square) -> None:
        if (not self.contains(square) or square in self.visited
                or (self.path and square not in self.neighbours[self.path[-1]])):
            raise ValueError("Illegal visit")
        self.path.append(square)
        self.visited.add(square)

    def undo(self) -> None:
        self.visited.remove(self.path.pop())

    def candidates(self) -> list[Square]:
        return [s for s in self.neighbours[self.path[-1]] if s not in self.visited]

    def degree(self, square: Square) -> int:
        return sum(s not in self.visited for s in self.neighbours[square])

    def __str__(self) -> str:
        labels = {s: str(i) for i, s in enumerate(self.path, 1)}
        width = len(str(self.rows * self.cols))
        return "\n".join(" ".join(labels.get((r, c), ".").rjust(width)
                                  for c in range(self.cols)) for r in range(self.rows))
