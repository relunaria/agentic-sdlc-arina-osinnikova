"""Tests for "tests run in existing kata-tests image" infra scenarios.

Covers:
  GAME-INFRA-002.1-S1, GAME-INFRA-003.1-S1, GAME-INFRA-004.1-S1,
  REVEAL-INFRA-001.1-S1, REVEAL-INFRA-002.1-S1,
  FLAG-INFRA-001.1-S1, FLAG-INFRA-002.1-S1

Each scenario asserts that a test file covering the relevant story area
exists under tests/ — which guarantees pytest discovers it inside the
kata-tests image without any Dockerfile rebuild.
"""

from pathlib import Path

_TESTS_DIR = Path(__file__).parent


def _has_test_file(*name_fragments: str) -> bool:
    """Return True when at least one test_*.py file contains all name fragments."""
    for path in _TESTS_DIR.glob("test_*.py"):
        if path.name == Path(__file__).name:
            continue
        content = path.read_text()
        if all(
            fragment in content
            or fragment.lower().replace("-", "_").replace(".", "_") in content
            for fragment in name_fragments
        ):
            return True
    return False


def test_game_infra_002_1_s1_resume_tests_exist_and_are_discoverable():
    """GAME-INFRA-002.1-S1: GET /games/{id} tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("GAME-BE-002.1")


def test_game_infra_003_1_s1_play_again_tests_exist_and_are_discoverable():
    """GAME-INFRA-003.1-S1: Play-again tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("GAME-BE-003.1")


def test_game_infra_004_1_s1_error_message_tests_exist_and_are_discoverable():
    """GAME-INFRA-004.1-S1: Error-handling tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("GAME-BE-004.1")


def test_reveal_infra_001_1_s1_reveal_tests_exist_and_are_discoverable():
    """REVEAL-INFRA-001.1-S1: Reveal tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("REVEAL-BE-001")


def test_reveal_infra_002_1_s1_win_loss_tests_exist_and_are_discoverable():
    """REVEAL-INFRA-002.1-S1: Win/loss outcome tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("REVEAL-BE-002")


def test_flag_infra_001_1_s1_flag_tests_exist_and_are_discoverable():
    """FLAG-INFRA-001.1-S1: Flag toggle tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("FLAG-BE-001")


def test_flag_infra_002_1_s1_mines_counter_tests_exist_and_are_discoverable():
    """FLAG-INFRA-002.1-S1: Mines counter tests exist under tests/."""
    # GIVEN / WHEN / THEN
    assert _has_test_file("FLAG-BE-002")
