"""Tests for the Game Session module."""

from pathlib import Path

from minesweeper.game_session import GameSession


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


def test_game_be_001_2_s1_create_beginner_game(tmp_path: Path) -> None:
    """GAME-BE-001.2-S1: create_game("Beginner") produces correct GameState."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)

    # WHEN
    result = session.create_game("Beginner")

    # THEN
    assert result["status"] == "new"
    assert result["difficulty"] == "Beginner"
    assert result["board"]["rows"] == 9
    assert result["board"]["cols"] == 9
    assert len(result["board"]["cells"]) == 81
    for cell in result["board"]["cells"]:
        assert cell["has_mine"] is False
        assert cell["adjacent"] == 0
        assert cell["state"] == "hidden"
    assert result["id"] is not None
    assert len(fake_repo.save_calls) == 1
