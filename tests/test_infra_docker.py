"""Tests for GAME-INFRA-001.1 and GAME-INFRA-001.2: Dockerfile and pytest discovery."""

from pathlib import Path

import pytest

# The Dockerfile lives at the repo root. Inside the kata-tests Docker container
# only src/ and tests/ are copied, so the Dockerfile is not present there.
# Tests that read it are skipped in that environment.
_REPO_ROOT = Path(__file__).parent.parent
_DOCKERFILE = _REPO_ROOT / "Dockerfile"
_REQUIRES_DOCKERFILE = pytest.mark.skipif(
    not _DOCKERFILE.exists(),
    reason="Dockerfile not present in this runtime environment",
)


# ---------------------------------------------------------------------------
# GAME-INFRA-001.1 — Dockerfile content
# ---------------------------------------------------------------------------


@_REQUIRES_DOCKERFILE
def test_game_infra_001_1_s1_dockerfile_uses_python_base_image():
    """GAME-INFRA-001.1-S1: Dockerfile has python:3.12-slim base and installs deps."""
    # GIVEN / WHEN
    content = _DOCKERFILE.read_text()

    # THEN
    assert "python:3.12-slim" in content
    assert "requirements.txt" in content
    assert "pip install" in content


@_REQUIRES_DOCKERFILE
def test_game_infra_001_1_s2_dockerfile_has_test_target_running_pytest():
    """GAME-INFRA-001.1-S2: Dockerfile test target runs pytest as CMD."""
    # GIVEN / WHEN
    content = _DOCKERFILE.read_text()

    # THEN
    assert "AS test" in content
    assert "pytest" in content


def test_game_infra_001_1_s3_requirements_txt_has_no_message_broker():
    """GAME-INFRA-001.1-S3: requirements.txt has no message-broker client."""
    # GIVEN
    req = _REPO_ROOT / "requirements.txt"

    # WHEN
    content = req.read_text().lower()

    # THEN
    broker_packages = ["pika", "kafka", "celery", "kombu", "aio-pika", "redis"]
    for pkg in broker_packages:
        assert pkg not in content, f"Unexpected broker package: {pkg}"


# ---------------------------------------------------------------------------
# GAME-INFRA-001.2 — pytest discovery and src/ import resolution
# ---------------------------------------------------------------------------


def test_game_infra_001_2_s1_pytest_discovers_tests_under_tests_dir():
    """GAME-INFRA-001.2-S1: tests/ directory contains discoverable test files."""
    # GIVEN
    tests_dir = Path(__file__).parent

    # WHEN
    test_files = list(tests_dir.glob("test_*.py"))

    # THEN
    assert len(test_files) >= 1


def test_game_infra_001_2_s2_src_imports_resolve():
    """GAME-INFRA-001.2-S2: Imports from src/minesweeper resolve without error."""
    # GIVEN / WHEN
    from minesweeper.board_management import create_empty

    # THEN
    board = create_empty(9, 9)
    assert board.rows == 9
    assert board.cols == 9
