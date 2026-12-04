import json
import logging

import pytest
from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


@pytest.fixture
def client(repo):
    app.dependency_overrides[get_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


def _new_game(client):
    return client.post("/games", json={"difficulty": "Beginner"}).json()["id"]


def _update(repo, game_id, status=None, revealed=None):
    stored = repo.load(game_id)
    board = json.loads(stored["board"])
    for cell in board["cells"]:
        if (cell["row"], cell["col"]) == revealed:
            cell["state"] = "revealed"
    stored["board"] = json.dumps(board)
    if status:
        stored["status"] = status
    repo.save(stored)


def _cell(board, row, col):
    return next(c for c in board["cells"] if (c["row"], c["col"]) == (row, col))


def test_flag_be_001_1_s1_flag_hidden_cell_returns_200(client):
    # GIVEN
    game_id = _new_game(client)

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    # THEN
    assert response.status_code == 200
    assert _cell(response.json()["board"], 1, 1)["state"] == "flagged"


def test_flag_be_001_1_s2_flag_revealed_cell_returns_422(client, repo):
    # GIVEN
    game_id = _new_game(client)
    _update(repo, game_id, status="in_progress", revealed=(1, 1))

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    # THEN
    assert response.status_code == 422
    assert response.json() == {"detail": "Cannot flag a revealed cell"}


def test_flag_be_001_1_s3_finished_game_returns_409(client, repo):
    # GIVEN
    game_id = _new_game(client)
    _update(repo, game_id, status="lost")

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 409
    assert response.json() == {"detail": "Game already finished"}


def test_flag_be_001_1_s4_out_of_bounds_returns_422(client):
    # GIVEN
    game_id = _new_game(client)

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 9, "col": 0})

    # THEN
    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid coordinates"}


def test_flag_infra_001_2_s1_flag_is_persisted(client, repo):
    # GIVEN
    game_id = _new_game(client)

    # WHEN
    client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    # THEN
    stored = json.loads(repo.load(game_id)["board"])
    assert _cell(stored, 1, 1)["state"] == "flagged"


class _Collect(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(record.getMessage())


def test_flag_infra_001_4_s1_flag_is_logged_with_game_id(client):
    # GIVEN
    game_id = _new_game(client)
    logger = logging.getLogger("minesweeper.access")
    handler = _Collect()
    logger.addHandler(handler)

    try:
        # WHEN
        client.post(f"/games/{game_id}/flag", json={"row": 0, "col": 0})
    finally:
        # THEN
        logger.removeHandler(handler)

    assert len(handler.lines) == 1
    for part in (
        "method=POST",
        f"path=/games/{game_id}/flag",
        "status=200",
        "duration_ms=",
        f"game_id={game_id}",
    ):
        assert part in handler.lines[0]
