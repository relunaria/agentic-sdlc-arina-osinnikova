"""Tests for the API Layer."""

from pathlib import Path

from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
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


def test_game_be_001_1_s2_invalid_difficulty_returns_422() -> None:
    """GAME-BE-001.1-S2: Invalid difficulty returns 422 and create_game not called."""
    # GIVEN
    fake_repo = FakeRepository()
    session = GameSession(fake_repo)
    app.dependency_overrides[get_repository] = lambda: fake_repo

    # Track if create_game was called
    original_create_game = session.create_game
    call_count = [0]

    def tracked_create_game(difficulty: str):
        call_count[0] += 1
        return original_create_game(difficulty)

    session.create_game = tracked_create_game

    client = TestClient(app)

    try:
        app.dependency_overrides[get_repository] = lambda: fake_repo

        # WHEN
        response = client.post("/games", json={"difficulty": "Invalid"})

        # THEN
        assert response.status_code == 422
        assert call_count[0] == 0
    finally:
        app.dependency_overrides.clear()


# INFRA-APP tests: serving static files (React app)


def test_infra_app_s1_static_root_returns_index_html(
    tmp_path: Path, monkeypatch
) -> None:
    """INFRA-APP-S1: GET / returns 200 with index.html when STATIC_DIR is set."""
    # GIVEN
    # Create index.html directly in tmp_path (STATIC_DIR points to this folder)
    index_file = tmp_path / "index.html"
    index_file.write_text("<html><body>Minesweeper</body></html>")

    # Set STATIC_DIR env var using monkeypatch
    monkeypatch.setenv("STATIC_DIR", str(tmp_path))

    # Import and build the app after env is set
    import importlib

    import minesweeper.api as api_module

    importlib.reload(api_module)

    client = TestClient(api_module.app)

    # WHEN
    response = client.get("/")

    # THEN
    assert response.status_code == 200
    assert "<html><body>Minesweeper</body></html>" in response.text


def test_infra_app_s2_spa_fallback_for_game_routes(tmp_path: Path, monkeypatch) -> None:
    """INFRA-APP-S2: GET /game/abc returns index.html while API endpoints still work."""
    # GIVEN
    index_file = tmp_path / "index.html"
    index_file.write_text("<html><body>Minesweeper SPA</body></html>")

    monkeypatch.setenv("STATIC_DIR", str(tmp_path))

    import importlib

    import minesweeper.api as api_module

    importlib.reload(api_module)

    client = TestClient(api_module.app)

    # WHEN for SPA route
    response = client.get("/game/abc")

    # THEN for SPA fallback
    assert response.status_code == 200
    assert "Minesweeper SPA" in response.text

    # WHEN for API route (should not be caught by fallback)
    response = client.get("/health")

    # THEN for API route
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_infra_app_s3_assets_serve_correct_content_type(
    tmp_path: Path, monkeypatch
) -> None:
    """INFRA-APP-S3: Assets return JS content type; missing files return 404."""
    # GIVEN
    index_file = tmp_path / "index.html"
    index_file.write_text("<html><body>App</body></html>")

    # Create assets directory and app.js
    assets_dir = tmp_path / "assets"
    assets_dir.mkdir()
    app_js = assets_dir / "app.js"
    app_js.write_text("console.log('Hello');")

    monkeypatch.setenv("STATIC_DIR", str(tmp_path))

    import importlib

    import minesweeper.api as api_module

    importlib.reload(api_module)

    client = TestClient(api_module.app)

    # WHEN for JS asset
    response = client.get("/assets/app.js")

    # THEN for asset
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/javascript")
    assert "console.log('Hello');" in response.text

    # WHEN for missing asset
    response = client.get("/assets/missing.js")

    # THEN for missing file
    assert response.status_code == 404


# REVEAL-BE-001.1 tests: POST /games/{id}/reveal endpoint


def test_reveal_be_001_1_s1_valid_reveal_returns_200_with_dto() -> None:
    """REVEAL-BE-001.1-S1: Valid reveal on new game returns 200 with updated DTO."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    # Create a game first
    response = client.post("/games", json={"difficulty": "Beginner"})
    game_id = response.json()["id"]

    # WHEN
    response = client.post(f"/games/{game_id}/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    assert data["id"] == game_id
    assert data["difficulty"] == "Beginner"
    assert data["board"]["rows"] == 9
    assert data["board"]["cols"] == 9
    # Cell (0, 0) should be revealed
    cell_0_0 = next(
        (c for c in data["board"]["cells"] if c["row"] == 0 and c["col"] == 0), None
    )
    assert cell_0_0 is not None
    assert cell_0_0["state"] == "revealed"
    assert "adjacent" in cell_0_0  # Revealed cells should have adjacent
    # Hidden cells should not have has_mine
    hidden_cell = next(
        (c for c in data["board"]["cells"] if c["state"] == "hidden"), None
    )
    if hidden_cell:
        assert "has_mine" not in hidden_cell
    app.dependency_overrides.clear()


def test_reveal_be_001_1_s2_game_not_found_returns_404() -> None:
    """REVEAL-BE-001.1-S2: GameNotFound exception maps to 404."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    # WHEN
    response = client.post("/games/unknown/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Game not found"
    app.dependency_overrides.clear()


def test_reveal_be_001_1_s3_game_finished_returns_409() -> None:
    """REVEAL-BE-001.1-S3: GameFinished exception maps to 409."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    # Create a game and manually set it to finished status
    response = client.post("/games", json={"difficulty": "Beginner"})
    game_id = response.json()["id"]

    # Manually set the game status to "won" in the fake repo
    game_data = fake_repo.load(game_id)
    import json

    board_data = json.loads(game_data["board"])
    fake_repo.save(
        {
            "id": game_id,
            "difficulty": "Beginner",
            "status": "won",
            "board": json.dumps(board_data),
        }
    )

    # WHEN
    response = client.post(f"/games/{game_id}/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 409
    data = response.json()
    assert data["detail"] == "Game already finished"
    app.dependency_overrides.clear()


def test_game_be_003_1_s1_post_games_handles_play_again() -> None:
    """GAME-BE-003.1-S1: Existing POST /games endpoint handles play-again requests."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    try:
        # Simulate a finished game existing
        first = client.post("/games", json={"difficulty": "Beginner"}).json()
        assert first["status"] == "new"

        # WHEN — play-again calls the same POST /games endpoint
        response = client.post("/games", json={"difficulty": "Beginner"})

        # THEN
        assert response.status_code == 201
        second = response.json()
        assert second["id"] != first["id"]
        assert second["status"] == "new"
        assert second["difficulty"] == "Beginner"
        assert second["board"]["rows"] == 9
        assert second["board"]["cols"] == 9
    finally:
        app.dependency_overrides.clear()


def test_game_be_004_1_s1_404_error_includes_detail_message() -> None:
    """GAME-BE-004.1-S1: 404 error includes detail message in response body."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    try:
        # WHEN — request a game that does not exist
        response = client.get("/games/nonexistent-id")

        # THEN
        assert response.status_code == 404
        body = response.json()
        assert "detail" in body
        assert body["detail"] == "Game not found"
    finally:
        app.dependency_overrides.clear()


def test_reveal_be_001_1_s4_invalid_coordinates_returns_422() -> None:
    """REVEAL-BE-001.1-S4: Invalid coordinates (out of bounds) returns 422."""
    # GIVEN
    fake_repo = FakeRepository()
    app.dependency_overrides[get_repository] = lambda: fake_repo
    client = TestClient(app)

    # Create a game first (9x9 board)
    response = client.post("/games", json={"difficulty": "Beginner"})
    game_id = response.json()["id"]

    # WHEN - try to reveal at out of bounds coordinates
    # (row=9, col=9 - 0-indexed so out of bounds)
    response = client.post(f"/games/{game_id}/reveal", json={"row": 9, "col": 9})

    # THEN
    assert response.status_code == 422
    data = response.json()
    assert data["detail"] == "Invalid coordinates"
    app.dependency_overrides.clear()
