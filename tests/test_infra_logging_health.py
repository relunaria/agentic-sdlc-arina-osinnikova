"""Tests for GAME-INFRA-001.5: structured request logging and GET /health."""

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


def test_game_infra_001_5_s1_post_games_produces_structured_log_line(client, caplog):
    """GAME-INFRA-001.5-S1: POST /games produces one structured log line."""
    # GIVEN
    caplog.clear()

    # WHEN
    with caplog.at_level(logging.INFO, logger="minesweeper.access"):
        response = client.post("/games", json={"difficulty": "Beginner"})

    assert response.status_code == 201

    # THEN
    lines = [r.getMessage() for r in caplog.records if r.name == "minesweeper.access"]
    assert len(lines) == 1
    line = lines[0]
    assert "method=POST" in line
    assert "path=/games" in line
    assert "status=201" in line
    assert "duration_ms=" in line


def test_game_infra_001_5_s2_get_health_returns_200(client):
    """GAME-INFRA-001.5-S2: GET /health returns HTTP 200 with ok status."""
    # GIVEN / WHEN
    response = client.get("/health")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body.get("status") == "ok"
