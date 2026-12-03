"""Tests for the Game Session module."""

from dataclasses import replace

import pytest

from minesweeper import game_session
from minesweeper.game_session import GameFinished, GameSession


class FakeRepository:
    """Fake in-memory repository for testing."""

    def __init__(self) -> None:
        self.games: dict[str, dict] = {}
        self.save_calls: list[dict] = []

    def save(self, game: dict) -> None:
        """Save a game to memory."""
        self.games[game["id"]] = game
        self.save_calls.append(game)

    def load(self, game_id: str) -> dict | None:
        """Load a game from memory."""
        return self.games.get(game_id)


def test_game_be_001_2_s1_create_beginner_game():
    """GAME-BE-001.2-S1: create_game("Beginner") produces correct GameState."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    result = session.create_game("Beginner")

    # THEN
    assert result["status"] == "new"
    assert result["board"]["rows"] == 9
    assert result["board"]["cols"] == 9
    assert len(result["board"]["cells"]) == 81
    assert len(fake_repo.save_calls) == 1


def test_game_be_001_2_s2_create_expert_game():
    """GAME-BE-001.2-S2: create_game("Expert") produces a 16×30 board."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    result = session.create_game("Expert")

    # THEN
    assert result["board"]["rows"] == 16
    assert result["board"]["cols"] == 30
    assert result["status"] == "new"
    assert len(result["board"]["cells"]) == 480


def test_reveal_be_001_2_s1_beginner_first_reveal_places_10_mines():
    """REVEAL-BE-001.2-S1: Beginner first reveal places exactly 10 mines."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    game = session.create_game("Beginner")
    result = session.reveal(game["id"], 4, 4)

    # THEN
    assert result["status"] == "in_progress"

    # Find cell (4, 4)
    cell_4_4 = next(
        c for c in result["board"]["cells"] if c["row"] == 4 and c["col"] == 4
    )
    assert cell_4_4["has_mine"] is False

    # Count mines - should be 10 for Beginner
    mine_cells = [c for c in result["board"]["cells"] if c["has_mine"]]
    assert len(mine_cells) == 10

    # Persistence.save should be called (once for create, once for reveal)
    assert len(fake_repo.save_calls) == 2


def test_reveal_be_001_2_s2_second_reveal_skips_mine_placement(monkeypatch):
    """REVEAL-BE-001.2-S2: Second reveal skips mine placement."""
    # GIVEN
    calls = []

    def fake_place_mines(board, count, safe_cell, rng):
        calls.append(safe_cell)
        cells = [replace(c, has_mine=(c.row, c.col) == (8, 8)) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", fake_place_mines)
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)
    game = session.create_game("Beginner")
    session.reveal(game["id"], 8, 7)

    # WHEN
    result = session.reveal(game["id"], 7, 7)

    # THEN
    assert calls == [(8, 7)]
    assert result["status"] == "in_progress"
    cell = next(c for c in result["board"]["cells"] if (c["row"], c["col"]) == (7, 7))
    assert cell["state"] == "revealed"
    assert len(fake_repo.save_calls) == 3


def test_reveal_be_001_2_s3_reveal_raises_game_finished():
    """REVEAL-BE-001.2-S3: reveal() raises GameFinished when game finished."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    game = session.create_game("Beginner")
    saved_game = fake_repo.games[game["id"]]
    saved_game["status"] = "won"
    fake_repo.games[game["id"]] = saved_game

    # THEN
    with pytest.raises(GameFinished) as exc_info:
        session.reveal(game["id"], 0, 0)

    assert "Game already finished" in str(exc_info.value)

    # Persistence.save should NOT be called (exception is raised before save)
    assert len(fake_repo.save_calls) == 1  # Only from create_game


def test_reveal_be_001_2_s1b_reveal_updates_status_to_in_progress():
    """REVEAL-BE-001.2-S1b: reveal() updates status to in_progress on first reveal."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    game = session.create_game("Beginner")
    result = session.reveal(game["id"], 4, 4)

    # THEN
    assert result["status"] == "in_progress"


def test_reveal_be_001_2_s1c_expert_places_correct_mine_count():
    """REVEAL-BE-001.2-S1c: Expert first reveal places exactly 99 mines."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    game = session.create_game("Expert")
    result = session.reveal(game["id"], 8, 15)

    # THEN
    assert result["status"] == "in_progress"

    # Find cell (8, 15)
    cell_8_15 = next(
        c for c in result["board"]["cells"] if c["row"] == 8 and c["col"] == 15
    )
    assert cell_8_15["has_mine"] is False

    # Count mines - should be 99 for Expert
    mine_cells = [c for c in result["board"]["cells"] if c["has_mine"]]
    assert len(mine_cells) == 99


def _fixed_mines(monkeypatch, mines):
    def fake_place_mines(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) in mines) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", fake_place_mines)


def test_reveal_be_002_1_s1_revealing_a_mine_sets_status_lost(monkeypatch):
    """REVEAL-BE-002.1-S1: Revealing a mine sets status to lost and saves."""
    # GIVEN
    _fixed_mines(monkeypatch, {(8, 8)})
    repo = FakeRepository()
    session = GameSession(repo)
    game = session.create_game("Beginner")
    session.reveal(game["id"], 7, 7)

    # WHEN
    result = session.reveal(game["id"], 8, 8)

    # THEN
    assert result["status"] == "lost"
    assert repo.save_calls[-1]["status"] == "lost"


def test_reveal_be_002_1_s2_revealing_last_safe_cell_sets_status_won(monkeypatch):
    """REVEAL-BE-002.1-S2: Revealing the last safe cell sets status to won."""
    # GIVEN: every cell is a mine except (0, 0) and (0, 1)
    mines = {(r, c) for r in range(9) for c in range(9)} - {(0, 0), (0, 1)}
    _fixed_mines(monkeypatch, mines)
    repo = FakeRepository()
    session = GameSession(repo)
    game = session.create_game("Beginner")
    session.reveal(game["id"], 0, 0)

    # WHEN
    result = session.reveal(game["id"], 0, 1)

    # THEN
    assert result["status"] == "won"
    assert repo.save_calls[-1]["status"] == "won"
