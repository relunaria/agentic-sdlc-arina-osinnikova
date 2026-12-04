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


def test_flag_be_001_1_s2_flag_revealed_cell_returns_422(client, repo):
    game_id = _new_game(client)
    _update(repo, game_id, status="in_progress", revealed=(1, 1))

    response = client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    assert response.status_code == 422
    assert response.json() == {"detail": "Cannot flag a revealed cell"}


def test_flag_be_001_1_s3_finished_game_returns_409(client, repo):
    game_id = _new_game(client)
    _update(repo, game_id, status="lost")

    response = client.post(f"/games/{game_id}/flag", json={"row": 0, "col": 0})

    assert response.status_code == 409
    assert response.json() == {"detail": "Game already finished"}


def test_flag_be_001_1_s4_out_of_bounds_returns_422(client):
    game_id = _new_game(client)

    response = client.post(f"/games/{game_id}/flag", json={"row": 9, "col": 0})

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid coordinates"}


def test_flag_infra_001_2_s1_flag_is_persisted(client, repo):
    game_id = _new_game(client)

    client.post(f"/games/{game_id}/flag", json={"row": 1, "col": 1})

    stored = json.loads(repo.load(game_id)["board"])
    assert _cell(stored, 1, 1)["state"] == "flagged"
