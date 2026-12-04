"""Tests for GAME-INFRA-001.3: SQLite games table schema and row persistence."""

import json
import sqlite3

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


def test_game_infra_001_3_s1_games_table_created_with_correct_columns(tmp_path):
    """GAME-INFRA-001.3-S1: Table is created on first startup with required columns."""
    # GIVEN
    db_path = str(tmp_path / "fresh.db")

    # WHEN
    GameRepository(db_path)

    # THEN
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.execute("PRAGMA table_info(games)")
        columns = {row[1] for row in cursor.fetchall()}
    finally:
        conn.close()

    assert "id" in columns
    assert "difficulty" in columns
    assert "status" in columns
    assert "created_at" in columns
    assert "board" in columns


def test_game_infra_001_3_s2_post_games_inserts_one_row_with_correct_values(
    tmp_path, client
):
    """GAME-INFRA-001.3-S2: POST /games inserts one row; status=new, board mine-free."""
    # GIVEN
    db_path = str(tmp_path / "games.db")

    # WHEN
    response = client.post("/games", json={"difficulty": "Beginner"})
    assert response.status_code == 201

    # THEN — inspect the raw SQLite row
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute("SELECT * FROM games").fetchall()
    finally:
        conn.close()

    assert len(rows) == 1
    # find column index by name
    conn2 = sqlite3.connect(db_path)
    conn2.row_factory = sqlite3.Row
    try:
        row = conn2.execute("SELECT * FROM games").fetchone()
        assert row["status"] == "new"
        board = json.loads(row["board"])
        assert board["rows"] == 9
        assert board["cols"] == 9
        mine_cells = [c for c in board["cells"] if c.get("has_mine")]
        assert len(mine_cells) == 0
    finally:
        conn2.close()
