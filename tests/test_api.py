"""Tests for the API Layer."""

from pathlib import Path

from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository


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


def get_fake_repository():
    """Override dependency to use fake repository."""
    return FakeRepository()


def test_game_be_001_1_s1_post_games_returns_201_with_dto(tmp_path: Path) -> None:
    """GAME-BE-001.1-S1: POST /games with valid difficulty returns 201 with DTO."""
    # GIVEN
    app.dependency_overrides[get_repository] = get_fake_repository
    client = TestClient(app)

    try:
        # WHEN
        response = client.post("/games", json={"difficulty": "Beginner"})

        # THEN
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["difficulty"] == "Beginner"
        assert data["status"] == "new"
        assert data["board"]["rows"] == 9
        assert data["board"]["cols"] == 9
        assert len(data["board"]["cells"]) == 81
        for cell in data["board"]["cells"]:
            assert "has_mine" not in cell
            assert "adjacent" not in cell
            assert cell["state"] == "hidden"
            assert cell["row"] is not None
            assert cell["col"] is not None
    finally:
        app.dependency_overrides.clear()
