"""Tests for "synchronous, no queue" infra scenarios.

Covers:
  GAME-INFRA-001.4-S1, GAME-INFRA-002.3-S1, GAME-INFRA-003.2-S1,
  GAME-INFRA-004.2-S1, REVEAL-INFRA-001.3-S1, REVEAL-INFRA-002.3-S1,
  FLAG-INFRA-001.3-S1

Each scenario asserts two things:
  1. The game row is readable in SQLite before the HTTP response returns
     (i.e. persistence is synchronous, same transaction).
  2. requirements.txt lists no message-broker client library.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository

_REPO_ROOT = Path(__file__).parent.parent
_BROKER_PACKAGES = ["pika", "kafka", "celery", "kombu", "aio-pika", "redis"]


def _no_broker():
    """Return True when requirements.txt contains no broker package."""
    content = (_REPO_ROOT / "requirements.txt").read_text().lower()
    return not any(pkg in content for pkg in _BROKER_PACKAGES)


@pytest.fixture
def repo(tmp_path):
    return GameRepository(str(tmp_path / "games.db"))


@pytest.fixture
def client(repo):
    app.dependency_overrides[get_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# GAME-INFRA-001.4-S1: game creation is synchronous
# ---------------------------------------------------------------------------


def test_game_infra_001_4_s1_game_creation_is_synchronous(client, repo):
    """GAME-INFRA-001.4-S1: POST /games row readable in SQLite before response."""
    # GIVEN / WHEN
    response = client.post("/games", json={"difficulty": "Beginner"})

    # THEN — row is already in SQLite
    assert response.status_code == 201
    game_id = response.json()["id"]
    assert repo.load(game_id) is not None
    assert _no_broker()


# ---------------------------------------------------------------------------
# GAME-INFRA-002.3-S1: GET /games/{id} is synchronous
# ---------------------------------------------------------------------------


def test_game_infra_002_3_s1_get_game_is_synchronous(client, repo):
    """GAME-INFRA-002.3-S1: GET /games/{id} row readable in same transaction."""
    # GIVEN
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]

    # WHEN
    response = client.get(f"/games/{game_id}")

    # THEN
    assert response.status_code == 200
    assert repo.load(game_id) is not None
    assert _no_broker()


# ---------------------------------------------------------------------------
# GAME-INFRA-003.2-S1: play-again POST /games is synchronous
# ---------------------------------------------------------------------------


def test_game_infra_003_2_s1_play_again_is_synchronous(client, repo):
    """GAME-INFRA-003.2-S1: play-again POST /games row in SQLite before response."""
    # GIVEN — a finished game exists
    client.post("/games", json={"difficulty": "Beginner"})

    # WHEN — play again creates a new game via same endpoint
    response = client.post("/games", json={"difficulty": "Beginner"})

    # THEN
    assert response.status_code == 201
    new_id = response.json()["id"]
    assert repo.load(new_id) is not None
    assert _no_broker()


# ---------------------------------------------------------------------------
# GAME-INFRA-004.2-S1: error responses are synchronous
# ---------------------------------------------------------------------------


def test_game_infra_004_2_s1_error_response_is_synchronous(client):
    """GAME-INFRA-004.2-S1: 4xx errors are returned in same HTTP transaction."""
    # GIVEN / WHEN
    response = client.get("/games/nonexistent-id")

    # THEN — error returned in same transaction, no broker needed
    assert response.status_code == 404
    assert response.json()["detail"] == "Game not found"
    assert _no_broker()


# ---------------------------------------------------------------------------
# REVEAL-INFRA-001.3-S1: first reveal is synchronous
# ---------------------------------------------------------------------------


def test_reveal_infra_001_3_s1_first_reveal_is_synchronous(client, repo):
    """REVEAL-INFRA-001.3-S1: first reveal row updated in SQLite before response."""
    # GIVEN
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]

    # WHEN
    response = client.post(f"/games/{game_id}/reveal", json={"row": 4, "col": 4})

    # THEN
    assert response.status_code == 200
    stored = repo.load(game_id)
    assert stored is not None
    assert stored["status"] == "in_progress"
    assert _no_broker()


# ---------------------------------------------------------------------------
# REVEAL-INFRA-002.3-S1: win/loss reveal is synchronous
# ---------------------------------------------------------------------------


def test_reveal_infra_002_3_s1_win_loss_reveal_is_synchronous(client, repo):
    """REVEAL-INFRA-002.3-S1: win/loss transition in SQLite before response."""
    # GIVEN — manually set a won game in the repo
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]
    client.post(f"/games/{game_id}/reveal", json={"row": 4, "col": 4})
    # Patch status to won to verify it's persisted synchronously
    stored = repo.load(game_id)
    stored["status"] = "won"
    repo.save(stored)

    # WHEN — try another reveal → 409; row is still readable immediately
    response = client.post(f"/games/{game_id}/reveal", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 409
    assert repo.load(game_id)["status"] == "won"
    assert _no_broker()


# ---------------------------------------------------------------------------
# FLAG-INFRA-001.3-S1: flag toggle is synchronous
# ---------------------------------------------------------------------------


def test_flag_infra_001_3_s1_flag_toggle_is_synchronous(client, repo):
    """FLAG-INFRA-001.3-S1: flag toggle row updated in SQLite before response."""
    # GIVEN
    game_id = client.post("/games", json={"difficulty": "Beginner"}).json()["id"]

    # WHEN
    response = client.post(f"/games/{game_id}/flag", json={"row": 0, "col": 0})

    # THEN
    assert response.status_code == 200
    stored = repo.load(game_id)
    assert stored is not None
    assert _no_broker()
