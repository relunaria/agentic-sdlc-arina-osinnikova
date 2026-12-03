"""Tests for structured request logging (§8.6)."""

import logging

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
