"""Tests for REVEAL-INFRA-002.2: won/lost outcomes are persisted to SQLite."""

import json
from dataclasses import replace

import pytest

from minesweeper import game_session
from minesweeper.game_session import GameSession
from minesweeper.persistence import GameRepository


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


def _fix_mines(monkeypatch, mines):
    def fixed_place(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) in mines) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", fixed_place)


def test_reveal_infra_002_2_s1_loss_outcome_is_persisted(monkeypatch, repo):
    """REVEAL-INFRA-002.2-S1: Loss outcome is persisted correctly."""
    # GIVEN
    mines = {(8, 8)}
    _fix_mines(monkeypatch, mines)
    session = GameSession(repo)
    game = session.create_game("Beginner")
    # First reveal to transition to in_progress
    session.reveal(game["id"], 7, 7)

    # WHEN — reveal a mine cell to trigger loss
    session.reveal(game["id"], 8, 8)

    # THEN
    stored = repo.load(game["id"])
    assert stored["status"] == "lost"
    board = json.loads(stored["board"])
    mine_cell = next(c for c in board["cells"] if (c["row"], c["col"]) == (8, 8))
    assert mine_cell["state"] == "revealed"
    assert mine_cell["has_mine"] is True
    # Reload via session to confirm persistence
    reloaded = session.get_game(game["id"])
    assert reloaded["status"] == "lost"


def test_reveal_infra_002_2_s2_won_outcome_is_persisted(monkeypatch, repo):
    """REVEAL-INFRA-002.2-S2: Win outcome is persisted correctly."""
    # GIVEN — only (0, 0) and (0, 1) are safe
    mines = {(r, c) for r in range(9) for c in range(9)} - {(0, 0), (0, 1)}
    _fix_mines(monkeypatch, mines)
    session = GameSession(repo)
    game = session.create_game("Beginner")
    session.reveal(game["id"], 0, 0)

    # WHEN — reveal the last safe cell → won
    session.reveal(game["id"], 0, 1)

    # THEN
    stored = repo.load(game["id"])
    assert stored["status"] == "won"
    board = json.loads(stored["board"])
    non_mine_cells = [c for c in board["cells"] if not c["has_mine"]]
    assert all(c["state"] == "revealed" for c in non_mine_cells)
