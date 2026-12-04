import pytest
from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository


@pytest.fixture
def client(tmp_path):
    repo = GameRepository(str(tmp_path / "games.db"))
    app.dependency_overrides[get_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_flag_be_002_1_s1_responses_include_difficulty(client):
    # GIVEN
    game_id = client.post("/games", json={"difficulty": "Expert"}).json()["id"]

    # WHEN
    revealed = client.post(f"/games/{game_id}/reveal", json={"row": 0, "col": 0})
    resumed = client.get(f"/games/{game_id}")

    # THEN
    assert revealed.json()["difficulty"] == "Expert"
    assert resumed.json()["difficulty"] == "Expert"
