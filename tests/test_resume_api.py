import logging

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
    # GIVEN
    created = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN
    response = client.get(f"/games/{created['id']}")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["difficulty"] == "Beginner"
    assert body["status"] == created["status"]
    assert (body["board"]["rows"], body["board"]["cols"]) == (9, 9)
    for cell in body["board"]["cells"]:
        assert set(cell) == {"row", "col", "state"}


def test_game_be_002_1_s2_unknown_returns_404(client):
    # GIVEN no game with id "unknown"
    # WHEN
    response = client.get("/games/unknown")

    # THEN
    assert response.status_code == 404
    assert response.json() == {"detail": "Game not found"}


class _Collect(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(record.getMessage())


def test_game_infra_002_4_s1_get_is_logged_with_game_id(client):
    # GIVEN
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]
    logger = logging.getLogger("minesweeper.access")
    handler = _Collect()
    logger.addHandler(handler)
    # WHEN
    try:
        client.get(f"/games/{game_id}")
    finally:
        logger.removeHandler(handler)

    # THEN
    assert len(handler.lines) == 1
    line = handler.lines[0]
    for part in (
        "method=GET",
        f"path=/games/{game_id}",
        "status=200",
        "duration_ms=",
        f"game_id={game_id}",
    ):
        assert part in line
