import json

import pytest

from minesweeper.game_session import GameSession
from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


def _cell(board, row, col):
    return next(c for c in board["cells"] if (c["row"], c["col"]) == (row, col))


def _game_with_status(repo, session, status):
    game_id = session.create_game("Beginner")["id"]
    repo.save({**repo.load(game_id), "status": status})
    return game_id


def test_flag_be_001_2_s1_toggle_flag_flags_and_persists(repo):
    session = GameSession(repo)
    game_id = _game_with_status(repo, session, "in_progress")

    game = session.toggle_flag(game_id, 2, 2)

    assert _cell(game["board"], 2, 2)["state"] == "flagged"
    assert game["status"] == "in_progress"
    stored = json.loads(repo.load(game_id)["board"])
    assert _cell(stored, 2, 2)["state"] == "flagged"
