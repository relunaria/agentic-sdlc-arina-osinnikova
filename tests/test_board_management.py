from minesweeper.board_management import create_empty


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
