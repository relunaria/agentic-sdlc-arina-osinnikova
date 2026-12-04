import json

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
    game_id = _new_game(client)

    response = client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    assert response.status_code == 200
    assert _cell(response.json()["board"], 1, 1)["state"] == "flagged"
