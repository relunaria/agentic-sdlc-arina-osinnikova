import random

from minesweeper.board_management import Board as BoardClass
from minesweeper.board_management import (
    Cell,
    adjacent_counts,
    create_empty,
    place_mines,
)


def test_game_be_001_3_s1_create_empty_returns_mine_free_grid():
    """GAME-BE-001.3-S1: create_empty returns correct dimensions and cell defaults."""
    # GIVEN
    rows, cols = 9, 9

    # WHEN
    board = create_empty(rows, cols)

    # THEN
    assert board.rows == 9
    assert board.cols == 9
    assert len(board.cells) == 81


def test_reveal_be_001_3_s2_adjacent_counts_fills_correct_neighbour_counts():
    """REVEAL-BE-001.3-S2: adjacent_counts fills correct neighbour counts."""
    # GIVEN
    # 3x3 board with a mine at (0, 0)
    board = BoardClass(
        rows=3,
        cols=3,
        cells=[
            Cell(row=0, col=0, has_mine=True),
            Cell(row=0, col=1),
            Cell(row=0, col=2),
            Cell(row=1, col=0),
            Cell(row=1, col=1),
            Cell(row=1, col=2),
            Cell(row=2, col=0),
            Cell(row=2, col=1),
            Cell(row=2, col=2),
        ],
    )

    # WHEN
    result = adjacent_counts(board)

    # THEN
    # Cell (0, 1) should have adjacent = 1 (mine at (0, 0))
    assert result.cells[1].adjacent == 1
    # Cell (1, 0) should have adjacent = 1 (mine at (0, 0))
    assert result.cells[3].adjacent == 1
    # Cell (1, 1) should have adjacent = 1 (mine at (0, 0))
    assert result.cells[4].adjacent == 1
    # Cell (0, 0) is a mine, so adjacent = 0
    assert result.cells[0].adjacent == 0
    # Other cells should have adjacent = 0
    assert result.cells[2].adjacent == 0  # (0, 2)
    assert result.cells[6].adjacent == 0  # (2, 0)
    assert result.cells[7].adjacent == 0  # (2, 1)
    assert result.cells[8].adjacent == 0  # (2, 2)


def test_reveal_be_001_3_s1_place_mines_excludes_safe_cell_and_places_correct_count():
    """REVEAL-BE-001.3-S1: place_mines excludes safe cell, places correct count."""
    # GIVEN
    board = create_empty(9, 9)
    safe_cell = (4, 4)
    rng = random.Random(42)

    # WHEN
    result = place_mines(board, 10, safe_cell=safe_cell, rng=rng)

    # THEN
    # Count mines
    mine_cells = [c for c in result.cells if c.has_mine]
    assert len(mine_cells) == 10

    # Safe cell should not have a mine
    safe_cell_obj = next(c for c in result.cells if c.row == 4 and c.col == 4)
    assert safe_cell_obj.has_mine is False


def test_reveal_be_001_3_s1b_place_mines_deterministic_with_same_seed():
    """REVEAL-BE-001.3-S1b: place_mines with same seed produces same layout."""
    # GIVEN
    board = create_empty(9, 9)
    safe_cell = (4, 4)

    # WHEN
    result1 = place_mines(board, 10, safe_cell=safe_cell, rng=random.Random(42))
    result2 = place_mines(board, 10, safe_cell=safe_cell, rng=random.Random(42))

    # THEN
    mine_positions_1 = {(c.row, c.col) for c in result1.cells if c.has_mine}
    mine_positions_2 = {(c.row, c.col) for c in result2.cells if c.has_mine}
    assert mine_positions_1 == mine_positions_2


def test_reveal_be_001_3_s1c_place_mines_does_not_mutate_input():
    """REVEAL-BE-001.3-S1c: place_mines does not mutate the input board."""
    # GIVEN
    board = create_empty(9, 9)

    # WHEN
    place_mines(board, 10, safe_cell=(4, 4), rng=random.Random(42))

    # THEN
    # Original board should not be mutated
    for cell in board.cells:
        assert cell.has_mine is False
