import json

import pytest

from minesweeper.game_session import GameSession
from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


def test_game_be_002_2_s1_get_game_returns_stored_state(repo):
    session = GameSession(repo)
    created = session.create_game("Beginner")

    game = session.get_game(created["id"])

    stored = repo.load(created["id"])
    assert game["id"] == stored["id"]
    assert game["difficulty"] == stored["difficulty"]
    assert game["status"] == stored["status"]
    assert game["board"] == json.loads(stored["board"])
