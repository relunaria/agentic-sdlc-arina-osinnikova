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


def test_game_story_002_s1_resume_returns_state_left(client):
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]
    left = client.post(f"/games/{game_id}/reveal", json={"row": 0, "col": 0}).json()

    response = client.get(f"/games/{game_id}")

    assert response.status_code == 200
    assert response.json() == left


def test_game_story_002_s2_unknown_game_returns_404(client):
    response = client.get("/games/nonexistent-id")

    assert response.status_code == 404
    assert response.json() == {"detail": "Game not found"}
