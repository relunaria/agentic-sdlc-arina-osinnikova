"""Performance scenario from §10.3."""

import time
from dataclasses import replace

from fastapi.testclient import TestClient

from minesweeper import game_session
from minesweeper.api import app, get_repository
from minesweeper.persistence import GameRepository

# 99 mines packed into the bottom rows, so a click at (0, 0) floods most of the board
MINES = {(r, c) for r in range(13, 16) for c in range(30)} | {
    (12, c) for c in range(21, 30)
}


def test_reveal_infra_001_4_s2_expert_max_flood_fill_p95_under_200ms(
    tmp_path, monkeypatch
):
    """REVEAL-INFRA-001.4-S2: Expert max flood fill responds within 200 ms (p95)."""

    # GIVEN
    def packed_mines(board, count, safe_cell, rng):
        cells = [replace(c, has_mine=(c.row, c.col) in MINES) for c in board.cells]
        return replace(board, cells=cells)

    monkeypatch.setattr(game_session, "place_mines", packed_mines)
    repo = GameRepository(tmp_path / "games.db")
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)
    durations = []
    try:
        # WHEN
        for _ in range(20):
            game = client.post("/games", json={"difficulty": "Expert"}).json()
            start = time.perf_counter()
            response = client.post(
                f"/games/{game['id']}/reveal", json={"row": 0, "col": 0}
            )
            durations.append((time.perf_counter() - start) * 1000)
            assert response.status_code == 200
    finally:
        app.dependency_overrides.clear()

    # THEN
    durations.sort()
    p95 = durations[int(len(durations) * 0.95) - 1]
    assert p95 < 200, f"p95 = {p95:.1f} ms"
