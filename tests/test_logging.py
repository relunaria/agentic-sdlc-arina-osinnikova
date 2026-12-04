"""Tests for structured request logging (§8.6)."""

import logging
from dataclasses import replace

from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository


def test_reveal_infra_001_4_s1_reveal_request_logged_with_game_id(tmp_path, caplog):
    """REVEAL-INFRA-001.4-S1: Reveal request produces one log line with game_id."""
    # GIVEN
    repo = GameRepository(tmp_path / "games.db")
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)
    try:
        game = client.post("/games", json={"difficulty": "Beginner"}).json()
        caplog.clear()

        # WHEN
        with caplog.at_level(logging.INFO, logger="minesweeper.access"):
            client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})
    finally:
        app.dependency_overrides.clear()

    # THEN
    lines = [r.getMessage() for r in caplog.records if r.name == "minesweeper.access"]
    assert len(lines) == 1
    line = lines[0]
    assert "method=POST" in line
    assert f"path=/games/{game['id']}/reveal" in line
    assert "status=200" in line
    assert "duration_ms=" in line
    assert f"game_id={game['id']}" in line


def test_reveal_infra_002_4_s1_loss_triggering_reveal_is_logged(tmp_path, caplog):
    """REVEAL-INFRA-002.4-S1: Loss-triggering reveal logged with status 200."""

    # GIVEN — fix mines so (0, 0) is a mine
    def fixed_place(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) == (0, 0)) for c in board.cells]
        return replace(board, cells=cells)

    repo = GameRepository(tmp_path / "games.db")
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)
    try:
        game = client.post("/games", json={"difficulty": "Beginner"}).json()
        # First reveal to transition to in_progress (safe cell, not (0,0))
        client.post(f"/games/{game['id']}/reveal", json={"row": 4, "col": 4})
        caplog.clear()

        import minesweeper.game_session as gs_mod

        original = gs_mod.place_mines
        gs_mod.place_mines = fixed_place

        # WHEN — reveal (0, 0) which now has a mine → loss
        with caplog.at_level(logging.INFO, logger="minesweeper.access"):
            client.post(f"/games/{game['id']}/reveal", json={"row": 0, "col": 0})

        gs_mod.place_mines = original
    finally:
        app.dependency_overrides.clear()

    # THEN
    lines = [r.getMessage() for r in caplog.records if r.name == "minesweeper.access"]
    assert len(lines) == 1
    line = lines[0]
    assert "method=POST" in line
    assert f"path=/games/{game['id']}/reveal" in line
    assert "status=200" in line
    assert "duration_ms=" in line
    assert f"game_id={game['id']}" in line
