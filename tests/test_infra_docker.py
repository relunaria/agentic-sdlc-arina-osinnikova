"""Tests for GAME-INFRA-001.1 and GAME-INFRA-001.2: Dockerfile and pytest discovery."""

import ast
import sys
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


def test_game_infra_001_1_s3_every_third_party_import_is_in_requirements():
    """GAME-INFRA-001.1-S3: a package imported by src/ but missing from
    requirements.txt would fail pytest collection with ModuleNotFoundError,
    so every third-party import in src/ must be declared."""
    # GIVEN
    stdlib = set(sys.stdlib_module_names) | {"minesweeper"}
    provided_by = {"pydantic": "fastapi", "starlette": "fastapi"}
    requirements = {
        line.split("==")[0].strip().lower()
        for line in (_REPO_ROOT / "requirements.txt").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }

    # WHEN
    imported = set()
    for path in (_REPO_ROOT / "src").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                imported |= {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                imported.add(node.module.split(".")[0])

    # THEN
    missing = {
        name
        for name in imported - stdlib
        if provided_by.get(name, name) not in requirements
    }
    assert missing == set(), f"Imported but not in requirements.txt: {missing}"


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
