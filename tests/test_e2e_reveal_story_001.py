"""E2E tests for REVEAL-STORY-001: Reveal a cell (first click — safe)."""

import json
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from minesweeper import game_session
from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository

# Fixed Beginner layout: a mine wall encloses the bottom-right pocket,
# so the first click never wins the game, plus a mine column on the right.
MINES = {(6, 6), (6, 7), (6, 8), (7, 6), (8, 6), (0, 8), (1, 8), (2, 8), (3, 8), (4, 8)}


@pytest.fixture
def repo(tmp_path):
    return GameRepository(tmp_path / "games.db")


@pytest.fixture
def client(repo, monkeypatch):
    def fixed_place_mines(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) in MINES) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", fixed_place_mines)
    app.dependency_overrides[get_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


def _cell(data, row, col):
    return next(c for c in data["board"]["cells"] if (c["row"], c["col"]) == (row, col))


def test_reveal_story_001_s1_first_click_reveals_cell_and_starts_game(client):
    """REVEAL-STORY-001-S1: First click reveals the cell, status becomes in_progress."""
    # GIVEN
    game = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    cell = _cell(data, 4, 4)
    assert cell["state"] == "revealed"
    assert isinstance(cell["adjacent"], int)
    assert all("has_mine" not in c for c in data["board"]["cells"])


def test_reveal_story_001_s2_first_click_on_empty_cell_flood_fills(client):
    """REVEAL-STORY-001-S2: First click on an empty cell reveals a flood-fill area."""
    # GIVEN
    game = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    revealed = [c for c in data["board"]["cells"] if c["state"] == "revealed"]
    assert len(revealed) > 1
    frontier = _cell(data, 0, 7)
    assert frontier["state"] == "revealed"
    assert frontier["adjacent"] == 2


def test_reveal_story_001_s3_reveal_on_finished_game_returns_409(client, repo):
    """REVEAL-STORY-001-S3: Reveal on an already-finished game returns 409."""
    # GIVEN
    game = client.post("/games", json={"difficulty": "Beginner"}).json()
    client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})
    lost = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 8})
    assert lost.json()["status"] == "lost"
    stored_before = repo.load(game["id"])

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 5, "col": 5})

    # THEN
    assert response.status_code == 409
    assert response.json() == {"detail": "Game already finished"}
    assert repo.load(game["id"]) == stored_before


def test_reveal_story_001_s4_out_of_bounds_returns_422(client, repo):
    """REVEAL-STORY-001-S4: Reveal with out-of-bounds coordinates returns 422."""
    # GIVEN
    game = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 9, "col": 9})

    # THEN
    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid coordinates"}
    assert repo.load(game["id"])["status"] == "new"


def test_reveal_story_001_s5_unknown_game_returns_404(client):
    """REVEAL-STORY-001-S5: Reveal on an unknown game id returns 404."""
    # GIVEN / WHEN
    response = client.post("/games/nonexistent-id/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 404
    assert response.json() == {"detail": "Game not found"}


def test_reveal_infra_001_2_s1_first_reveal_persists_mines_and_status(client, repo):
    """REVEAL-INFRA-001.2-S1: Updated game state is persisted after first reveal."""
    # GIVEN
    game = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN
    client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})

    # THEN
    stored = repo.load(game["id"])
    assert stored["status"] == "in_progress"
    cells = json.loads(stored["board"])["cells"]
    assert sum(c["has_mine"] for c in cells) == 10
    assert any(c["adjacent"] > 0 for c in cells)
    clicked = next(c for c in cells if (c["row"], c["col"]) == (4, 4))
    assert clicked["state"] == "revealed"
