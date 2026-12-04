import json

import pytest

from minesweeper.game_session import GameNotFound, GameSession
from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


def test_game_be_002_2_s1_get_game_returns_stored_state(repo):
    # GIVEN
    session = GameSession(repo)
    created = session.create_game("Beginner")

    # WHEN
    game = session.get_game(created["id"])

    # THEN
    stored = repo.load(created["id"])
    assert game["id"] == stored["id"]
    assert game["difficulty"] == stored["difficulty"]
    assert game["status"] == stored["status"]
    assert game["board"] == json.loads(stored["board"])


def test_game_be_002_2_s2_get_game_unknown_raises(repo):
    # GIVEN no game with id "unknown"
    # WHEN / THEN
    with pytest.raises(GameNotFound):
        GameSession(repo).get_game("unknown")
