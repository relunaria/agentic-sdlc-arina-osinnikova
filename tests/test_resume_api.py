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


def test_game_be_002_1_s1_get_returns_game_dto(client):
    created = client.post("/games", json={"difficulty": "Beginner"}).json()

    response = client.get(f"/games/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["difficulty"] == "Beginner"
    assert body["status"] == created["status"]
    assert (body["board"]["rows"], body["board"]["cols"]) == (9, 9)
    for cell in body["board"]["cells"]:
        assert set(cell) == {"row", "col", "state"}


def test_game_be_002_1_s2_unknown_returns_404(client):
    response = client.get("/games/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail": "Game not found"}
