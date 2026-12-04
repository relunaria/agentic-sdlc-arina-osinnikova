import json

import pytest

from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


def _board_json():
    cells = [
        {
            "row": r,
            "col": c,
            "has_mine": False,
            "adjacent": 0,
            "state": "revealed" if r == 0 or (r == 1 and c == 0) else "hidden",
        }
        for r in range(9)
        for c in range(9)
    ]
    return json.dumps({"rows": 9, "cols": 9, "cells": cells})


def test_game_infra_002_2_s1_load_returns_full_board(repo):
    # GIVEN
    repo.save(
        {
            "id": "abc-123",
            "difficulty": "Beginner",
            "board": _board_json(),
            "status": "in_progress",
        }
    )

    # WHEN
    game = repo.load("abc-123")

    # THEN
    assert (game["id"], game["difficulty"], game["status"]) == (
        "abc-123",
        "Beginner",
        "in_progress",
    )
    board = json.loads(game["board"])
    assert (board["rows"], board["cols"]) == (9, 9)
    assert len(board["cells"]) == 81
    assert sum(c["state"] == "revealed" for c in board["cells"]) == 10


def test_game_infra_002_2_s2_load_unknown_returns_none(repo):
    # GIVEN no row with id "unknown"
    # WHEN
    game = repo.load("unknown")

    # THEN
    assert game is None
