"""Tests for the Game Engine module (REVEAL-STORY-001)."""

from minesweeper.board_management import Board, Cell, create_empty
from minesweeper.game_engine import evaluate_status, reveal


def test_reveal_be_001_4_s1_reveal_numbered_cell_reveals_only_that_cell():
    """REVEAL-BE-001.4-S1: Reveal a numbered cell — only that cell is revealed."""
    # GIVEN
    board = create_empty(9, 9)
    for cell in board.cells:
        if cell.row == 2 and cell.col == 2:
            cell.adjacent = 3

    # WHEN
    result = reveal(board, 2, 2)

    # THEN
    target = next(c for c in result.cells if c.row == 2 and c.col == 2)
    assert target.state == "revealed"
    for cell in result.cells:
        if (cell.row, cell.col) != (2, 2):
            assert cell.state == "hidden"
    # the input board is not mutated
    assert all(cell.state == "hidden" for cell in board.cells)


def test_reveal_be_001_4_s2_reveal_empty_cell_triggers_flood_fill():
    """REVEAL-BE-001.4-S2: Reveal an empty cell triggers flood fill."""
    # GIVEN
    # 3x3 board: (0,0) is empty, its neighbours are numbered,
    # the rest of the board is beyond the frontier.
    cells = [
        Cell(row=0, col=0, adjacent=0),
        Cell(row=0, col=1, adjacent=1),
        Cell(row=0, col=2, adjacent=2),
        Cell(row=1, col=0, adjacent=1),
        Cell(row=1, col=1, adjacent=2),
        Cell(row=1, col=2, adjacent=2),
        Cell(row=2, col=0, adjacent=2),
        Cell(row=2, col=1, adjacent=2),
        Cell(row=2, col=2, adjacent=2),
    ]
    board = Board(rows=3, cols=3, cells=cells)

    # WHEN
    result = reveal(board, 0, 0)

    # THEN
    revealed = {(c.row, c.col) for c in result.cells if c.state == "revealed"}
    assert revealed == {(0, 0), (0, 1), (1, 0), (1, 1)}


def test_reveal_be_001_5_s1_all_non_mine_cells_revealed_returns_won():
    """REVEAL-BE-001.5-S1: All non-mine cells revealed -> won."""
    # GIVEN
    board = Board(
        rows=2,
        cols=2,
        cells=[
            Cell(row=0, col=0, has_mine=False, state="revealed"),
            Cell(row=0, col=1, has_mine=False, state="revealed"),
            Cell(row=1, col=0, has_mine=False, state="revealed"),
            Cell(row=1, col=1, has_mine=True, state="hidden"),
        ],
    )

    # WHEN
    result = evaluate_status(board)

    # THEN
    assert result == "won"


def test_reveal_be_001_5_s2_mine_cell_revealed_returns_lost():
    """REVEAL-BE-001.5-S2: A mine cell is revealed -> lost."""
    # GIVEN
    board = Board(
        rows=2,
        cols=2,
        cells=[
            Cell(row=0, col=0, has_mine=True, state="revealed"),
            Cell(row=0, col=1, has_mine=False, state="hidden"),
            Cell(row=1, col=0, has_mine=False, state="hidden"),
            Cell(row=1, col=1, has_mine=False, state="hidden"),
        ],
    )

    # WHEN
    result = evaluate_status(board)

    # THEN
    assert result == "lost"


def test_reveal_be_001_5_s3_some_non_mine_cells_hidden_returns_in_progress():
    """REVEAL-BE-001.5-S3: Some non-mine cells still hidden -> in_progress."""
    # GIVEN
    board = Board(
        rows=2,
        cols=2,
        cells=[
            Cell(row=0, col=0, has_mine=False, state="revealed"),
            Cell(row=0, col=1, has_mine=False, state="hidden"),
            Cell(row=1, col=0, has_mine=False, state="hidden"),
            Cell(row=1, col=1, has_mine=False, state="hidden"),
        ],
    )

    # WHEN
    result = evaluate_status(board)

    # THEN
    assert result == "in_progress"
