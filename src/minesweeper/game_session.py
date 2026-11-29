"""Game Session module - orchestrates game lifecycle and status."""

import json
import uuid
from pathlib import Path
from typing import Any

from minesweeper.board_management import create_empty
from minesweeper.persistence import GameRepository


class GameSession:
    """Orchestrates game lifecycle, delegates to Board Management and Persistence."""

    def __init__(self, persistence: GameRepository | None = None) -> None:
        self.persistence = persistence or GameRepository(Path(".games.db"))

    def create_game(self, difficulty: str) -> dict[str, Any]:
        """Create a new game with the specified difficulty."""
        difficulty_configs = {
            "Beginner": {"rows": 9, "cols": 9},
            "Intermediate": {"rows": 16, "cols": 16},
            "Expert": {"rows": 16, "cols": 30},
        }

        if difficulty not in difficulty_configs:
            raise ValueError(f"Unknown difficulty: {difficulty}")

        config = difficulty_configs[difficulty]
        board = create_empty(config["rows"], config["cols"])

        # Create game state
        game_state = {
            "id": str(uuid.uuid4()),
            "difficulty": difficulty,
            "status": "new",
            "board": {
                "rows": board.rows,
                "cols": board.cols,
                "cells": [
                    {
                        "row": cell.row,
                        "col": cell.col,
                        "has_mine": cell.has_mine,
                        "adjacent": cell.adjacent,
                        "state": cell.state,
                    }
                    for cell in board.cells
                ],
            },
        }

        # Persist
        self.persistence.save(
            {
                "id": game_state["id"],
                "difficulty": game_state["difficulty"],
                "status": game_state["status"],
                "board": json.dumps(game_state["board"]),
            }
        )

        return game_state
