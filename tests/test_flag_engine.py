from dataclasses import replace

from minesweeper.board_management import Board, Cell
from minesweeper.game_engine import toggle_flag


def _board(state):
    cells = [Cell(row=r, col=c) for r in range(3) for c in range(3)]
    cells[4] = replace(cells[4], state=state)  # cell (1, 1)
    return Board(rows=3, cols=3, cells=cells)


def _state(board, row, col):
    return next(c.state for c in board.cells if (c.row, c.col) == (row, col))


def test_flag_be_001_3_s1_hidden_becomes_flagged():
    assert _state(toggle_flag(_board("hidden"), 1, 1), 1, 1) == "flagged"


def test_flag_be_001_3_s2_flagged_becomes_hidden():
    assert _state(toggle_flag(_board("flagged"), 1, 1), 1, 1) == "hidden"
