"""E2E tests for REVEAL-STORY-002: win and loss."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from minesweeper import game_session
from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository

LOSS_MINES = {
    (6, 6),
    (6, 7),
    (6, 8),
    (7, 6),
    (8, 6),
    (0, 8),
    (1, 8),
    (2, 8),
    (3, 8),
    (4, 8),
}
WIN_MINES = {(r, c) for r in range(9) for c in range(9)} - {(0, 0), (0, 1)}


@pytest.fixture
def repo(tmp_path):
    return GameRepository(tmp_path / "games.db")


@pytest.fixture
def make_client(repo, monkeypatch):
    def _make(mines):
        def fixed_place_mines(board, count, safe_cell, rng):
            cells = [replace(c, has_mine=(c.row, c.col) in mines) for c in board.cells]
            return replace(board, cells=cells)

        monkeypatch.setattr(game_session, "place_mines", fixed_place_mines)
        app.dependency_overrides[get_repository] = lambda: repo
        return TestClient(app)

    yield _make
    app.dependency_overrides.clear()


def _mine_cells(data):
    return {(c["row"], c["col"]) for c in data["board"]["cells"] if c.get("has_mine")}


def test_reveal_story_002_s1_hitting_a_mine_loses_and_exposes_mines(make_client):
    """REVEAL-STORY-002-S1: Player hits a mine, game is lost and mines are exposed."""
    # GIVEN
    client = make_client(LOSS_MINES)
    game = client.post("/games", json={"difficulty": "Beginner"}).json()
    client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 8})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "lost"
    assert _mine_cells(data) == LOSS_MINES
    hit = next(c for c in data["board"]["cells"] if (c["row"], c["col"]) == (0, 8))
    assert hit["state"] == "revealed"


def test_reveal_story_002_s2_last_safe_cell_wins_and_exposes_mines(make_client):
    """REVEAL-STORY-002-S2: Revealing the last safe cell wins and exposes mines."""
    # GIVEN
    client = make_client(WIN_MINES)
    game = client.post("/games", json={"difficulty": "Beginner"}).json()
    client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 0})

    # WHEN
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 1})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "won"
    assert _mine_cells(data) == WIN_MINES
    safe = [c for c in data["board"]["cells"] if (c["row"], c["col"]) not in WIN_MINES]
    assert all(c["state"] == "revealed" for c in safe)


# REVEAL-STORY-002-S3 (409 on a finished game) is the same check as
# REVEAL-STORY-001-S3 in tests/test_e2e_reveal_story_001.py.
