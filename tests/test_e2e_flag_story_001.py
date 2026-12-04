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


def _cell(board, row, col):
    return next(c for c in board["cells"] if (c["row"], c["col"]) == (row, col))


def _game(client, repo, status, revealed=None):
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]
    stored = repo.load(game_id)
    board = json.loads(stored["board"])
    if revealed:
        _cell(board, *revealed)["state"] = "revealed"
    repo.save({**stored, "board": json.dumps(board), "status": status})
    return game_id


def test_flag_story_001_s1_flag_hidden_cell(client, repo):
    # GIVEN
    game_id = _game(client, repo, "in_progress")

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 2, "col": 3})

    # THEN
    assert response.status_code == 200
    assert _cell(response.json()["board"], 2, 3)["state"] == "flagged"
    stored = json.loads(repo.load(game_id)["board"])
    assert _cell(stored, 2, 3)["state"] == "flagged"


def test_flag_story_001_s2_flag_revealed_cell_rejected(client, repo):
    # GIVEN
    game_id = _game(client, repo, "in_progress", revealed=(2, 3))
    before = repo.load(game_id)

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 2, "col": 3})

    # THEN
    assert response.status_code == 422
    assert response.json() == {"detail": "Cannot flag a revealed cell"}
    assert repo.load(game_id) == before


def test_flag_story_001_s3_flag_on_finished_game_rejected(client, repo):
    # GIVEN
    game_id = _game(client, repo, "won")
    before = repo.load(game_id)

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 409
    assert response.json() == {"detail": "Game already finished"}
    assert repo.load(game_id) == before
