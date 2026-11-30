"""E2E tests for GAME-STORY-001: Create a new game."""

from pathlib import Path

from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository


def test_game_story_001_s1_successfully_create_beginner_game(tmp_path: Path) -> None:
    """GAME-STORY-001-S1: Successfully create a Beginner game with 9×9 board."""
    # GIVEN
    db_path = tmp_path / "games.db"
    repo = GameRepository(db_path)

    def get_test_repo():
        return repo

    app.dependency_overrides[get_repository] = get_test_repo
    client = TestClient(app)

    try:
        # WHEN
        response = client.post("/games", json={"difficulty": "Beginner"})

        # THEN
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "new"
        assert data["difficulty"] == "Beginner"
        assert data["id"] is not None and data["id"] != ""
        assert data["board"]["rows"] == 9
        assert data["board"]["cols"] == 9
        assert len(data["board"]["cells"]) == 81

        # Verify cells contain only position and state; no has_mine or adjacent
        for cell in data["board"]["cells"]:
            assert "has_mine" not in cell
            assert "adjacent" not in cell
            assert "row" in cell
            assert "col" in cell
            assert cell["state"] == "hidden"

        # Verify the game was persisted to the database
        game_id = data["id"]
        loaded_game = repo.load(game_id)
        assert loaded_game is not None
        assert loaded_game["id"] == game_id
        assert loaded_game["status"] == "new"
    finally:
        app.dependency_overrides.clear()


def test_game_story_001_s2_successfully_create_intermediate_game(
    tmp_path: Path,
) -> None:
    """GAME-STORY-001-S2: Successfully create an Intermediate game with 16×16 board."""
    # GIVEN
    db_path = tmp_path / "games.db"
    repo = GameRepository(db_path)

    def get_test_repo():
        return repo

    app.dependency_overrides[get_repository] = get_test_repo
    client = TestClient(app)

    try:
        # WHEN
        response = client.post("/games", json={"difficulty": "Intermediate"})

        # THEN
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "new"
        assert data["difficulty"] == "Intermediate"
        assert data["board"]["rows"] == 16
        assert data["board"]["cols"] == 16
        assert len(data["board"]["cells"]) == 256

        # Verify cells contain only position and state
        for cell in data["board"]["cells"]:
            assert "has_mine" not in cell
            assert "adjacent" not in cell
    finally:
        app.dependency_overrides.clear()


def test_game_story_001_s3_successfully_create_expert_game(tmp_path: Path) -> None:
    """GAME-STORY-001-S3: Successfully create an Expert game with 16×30 board."""
    # GIVEN
    db_path = tmp_path / "games.db"
    repo = GameRepository(db_path)

    def get_test_repo():
        return repo

    app.dependency_overrides[get_repository] = get_test_repo
    client = TestClient(app)

    try:
        # WHEN
        response = client.post("/games", json={"difficulty": "Expert"})

        # THEN
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "new"
        assert data["difficulty"] == "Expert"
        assert data["board"]["rows"] == 16
        assert data["board"]["cols"] == 30
        assert len(data["board"]["cells"]) == 480

        # Verify cells contain only position and state
        for cell in data["board"]["cells"]:
            assert "has_mine" not in cell
            assert "adjacent" not in cell
    finally:
        app.dependency_overrides.clear()
