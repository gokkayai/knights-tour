import pytest

from knights_tour.board import Board
from knights_tour.validation import knight_move, valid_tour


def test_graph():
    board = Board(8)
    assert [board.degree(s) for s in [(0, 0), (0, 4), (3, 3)]] == [2, 4, 8]
    for s, edges in board.neighbours.items():
        assert set(edges) == {t for t in board.neighbours if knight_move(s, t)}
        assert all(s in board.neighbours[t] for t in edges)


@pytest.mark.parametrize("square", [(-1, 0), (0, 4), (4, 0), (0.0, 1), (True, 1), (1,)])
def test_bad_square(square):
    with pytest.raises(ValueError):
        Board(4).visit(square)


def test_walk():
    board = Board(3)
    board.visit((0, 0))
    assert board.candidates() == [(1, 2), (2, 1)]
    assert board.degree((1, 2)) == 1
    board.visit((1, 2))
    assert board.candidates() == [(2, 0)]
    with pytest.raises(ValueError):
        board.visit((0, 0))
    board.undo()
    assert str(board) == "1 . .\n. . .\n. . ."
    with pytest.raises(ValueError):
        board.visit((1, 1))


def test_validation():
    board = Board(1)
    board.visit((0, 0))
    assert board.candidates() == []
    assert valid_tour(1, (0, 0), board.path)
    assert not valid_tour(1, (0, 1), board.path)
    assert not valid_tour(1, (1, 1), [(1, 1)])
    assert not valid_tour(1, (0, 0), [])
    assert not valid_tour(2, (0, 0), list(Board(2).neighbours))
    assert not valid_tour(3, (0, 0), [(0, 0), (1, 2)] * 4 + [(0, 0)])
    assert knight_move((1, 2), (0, 0))
    assert not knight_move((0, 0), (1, 1))


def test_invalid_start_types_cannot_alias_zero():
    for start in [(0.0, 0), (False, 0)]:
        assert not valid_tour(1, start, [(0, 0)])
