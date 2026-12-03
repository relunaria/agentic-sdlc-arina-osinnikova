import json
from pathlib import Path

from minesweeper.board_management import Board, Cell
from minesweeper.persistence import GameRepository


def test_game_be_001_4_s1_persistence_save_load_round_trip(tmp_path: Path) -> None:
    """GAME-BE-001.4-S1: Persistence save/load round-trip preserves board state."""
    # GIVEN
    repo = GameRepository(tmp_path / "games.db")
    # Create a board with one cell modified
    cells = []
    for r in range(9):
        for c in range(9):
            if r == 0 and c == 0:
                cells.append(
                    Cell(row=r, col=c, has_mine=True, adjacent=1, state="revealed")
                )
            else:
                cells.append(
                    Cell(row=r, col=c, has_mine=False, adjacent=0, state="hidden")
                )
    board = Board(rows=9, cols=9, cells=cells)
    game_id = "abc"
    game_data = {
        "id": game_id,
        "difficulty": "Beginner",
        "board": json.dumps(
            {
                "rows": board.rows,
                "cols": board.cols,
                "cells": [
                    {
                        "row": cell.row,
                        "col": cell.col,
                        "has_mine": cell.has_mine,
                        "adjacent": cell.adjacent,
                        "state": cell.state,
                    }
                    for cell in board.cells
                ],
            }
        ),
        "status": "new",
    }

    # WHEN
    repo.save(game_data)
    loaded_game = repo.load(game_id)

    # THEN
    assert loaded_game is not None
    assert loaded_game["id"] == game_id
    assert loaded_game["difficulty"] == "Beginner"
    loaded_board_data = json.loads(loaded_game["board"])
    assert loaded_board_data["rows"] == 9
    assert loaded_board_data["cols"] == 9
    assert len(loaded_board_data["cells"]) == 81
    assert loaded_board_data["cells"][0]["has_mine"] is True
    assert loaded_board_data["cells"][0]["adjacent"] == 1
    assert loaded_board_data["cells"][0]["state"] == "revealed"
    assert loaded_board_data["cells"][1]["has_mine"] is False
    assert loaded_board_data["cells"][1]["adjacent"] == 0
    assert loaded_board_data["cells"][1]["state"] == "hidden"


def test_game_be_001_4_s2_load_unknown_id_returns_none(tmp_path: Path) -> None:
    """GAME-BE-001.4-S2: Load of an unknown id returns None without exception."""
    # GIVEN
    repo = GameRepository(tmp_path / "games.db")

    # WHEN
    loaded_game = repo.load("unknown_id")

    # THEN
    assert loaded_game is None
