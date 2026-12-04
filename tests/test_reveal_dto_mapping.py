"""Tests for REVEAL-BE-002.2: API Layer DTO mine-exposure for won/lost status."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from minesweeper import game_session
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


# 10 mines arranged so safe reveals don't accidentally win
_LOSS_MINES = {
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
# Only (0, 0) and (0, 1) are safe — reveals (0,0) then (0,1) → won
_WIN_MINES = {(r, c) for r in range(9) for c in range(9)} - {(0, 0), (0, 1)}


def _fix_mines(monkeypatch, mines):
    def fixed_place(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) in mines) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", fixed_place)


def test_reveal_be_002_2_s1_in_progress_response_omits_has_mine(monkeypatch, client):
    """REVEAL-BE-002.2-S1: in_progress response omits has_mine on all cells."""
    # GIVEN
    _fix_mines(monkeypatch, _LOSS_MINES)
    game = client.post("/games", json={"difficulty": "Beginner"}).json()

    # WHEN — reveal a safe cell so status becomes in_progress
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    for cell in data["board"]["cells"]:
        assert (
            "has_mine" not in cell
        ), f"has_mine present on cell {cell['row']},{cell['col']}"


def test_reveal_be_002_2_s2_lost_response_includes_has_mine_on_mine_cells(
    monkeypatch, client
):
    """REVEAL-BE-002.2-S2: lost response includes has_mine on exactly 10 mine cells."""
    # GIVEN
    _fix_mines(monkeypatch, _LOSS_MINES)
    game = client.post("/games", json={"difficulty": "Beginner"}).json()
    # Trigger first reveal to place mines and go in_progress
    client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})

    # WHEN — click a mine cell to trigger loss
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 8})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "lost"
    mine_cells = [c for c in data["board"]["cells"] if c.get("has_mine")]
    assert len(mine_cells) == 10
    # The triggered cell is revealed and has has_mine
    triggered = next(
        c for c in data["board"]["cells"] if c["row"] == 0 and c["col"] == 8
    )
    assert triggered["state"] == "revealed"
    assert triggered.get("has_mine") is True
    # Non-mine cells do not have has_mine
    for cell in data["board"]["cells"]:
        if not cell.get("has_mine"):
            assert "has_mine" not in cell


def test_reveal_be_002_2_s3_won_response_includes_has_mine_on_mine_cells(
    monkeypatch, client
):
    """REVEAL-BE-002.2-S3: won response includes has_mine on exactly 10 mine cells."""
    # GIVEN
    _fix_mines(monkeypatch, _WIN_MINES)
    game = client.post("/games", json={"difficulty": "Beginner"}).json()
    # Reveal first safe cell → in_progress
    client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 0})

    # WHEN — reveal the last safe cell → won
    response = client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 1})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "won"
    mine_cells = [c for c in data["board"]["cells"] if c.get("has_mine")]
    assert len(mine_cells) == len(_WIN_MINES)
    # All non-mine cells are revealed
    non_mine_cells = [c for c in data["board"]["cells"] if not c.get("has_mine")]
    assert all(c["state"] == "revealed" for c in non_mine_cells)
