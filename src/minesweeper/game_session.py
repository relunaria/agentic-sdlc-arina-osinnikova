"""Game Session module - orchestrates game lifecycle and status."""

import json
import random
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

from minesweeper.board_management import (
    Board,
    Cell,
    adjacent_counts,
    create_empty,
    place_mines,
)
from minesweeper.game_engine import evaluate_status, reveal, toggle_flag
from minesweeper.persistence import GameRepository

# Mine counts by difficulty
DIFFICULTY_MINES = {
    "Beginner": 10,
    "Intermediate": 40,
    "Expert": 99,
}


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

    def get_game(self, game_id: str) -> dict[str, Any]:
        game = self.persistence.load(game_id)
        if game is None:
            raise GameNotFound(game_id)
        return {**game, "board": json.loads(game["board"])}

    def toggle_flag(self, game_id: str, row: int, col: int) -> dict[str, Any]:
        """Toggle a flag on a cell and persist the updated board."""
        game = self.get_game(game_id)
        board_data = game["board"]
        if not (0 <= row < board_data["rows"] and 0 <= col < board_data["cols"]):
            raise InvalidMove(f"Invalid coordinates: ({row}, {col})")
        if game["status"] in ("won", "lost"):
            raise GameFinished("Game already finished")
        board = Board(
            rows=board_data["rows"],
            cols=board_data["cols"],
            cells=[Cell(**c) for c in board_data["cells"]],
        )
        board = toggle_flag(board, row, col)
        board_data = {
            "rows": board.rows,
            "cols": board.cols,
            "cells": [asdict(c) for c in board.cells],
        }
        self.persistence.save({**game, "board": json.dumps(board_data)})
        return {**game, "board": board_data}

    def reveal(self, game_id: str, row: int, col: int) -> dict[str, Any]:
        """Reveal a cell on the game board.

        On first reveal (status="new"), places mines excluding the clicked cell.
        On subsequent reveals, reveals the cell and performs flood-fill if needed.
        """
        # Load the game
        game_data = self.persistence.load(game_id)
        if game_data is None:
            raise GameNotFound(f"Game not found: {game_id}")

        board_data = json.loads(game_data["board"])

        # Validate coordinates
        if row < 0 or row >= board_data["rows"] or col < 0 or col >= board_data["cols"]:
            raise InvalidMove(f"Invalid coordinates: ({row}, {col})")

        # Convert board data to Board object
        cells = [
            Cell(
                row=c["row"],
                col=c["col"],
                has_mine=c["has_mine"],
                adjacent=c["adjacent"],
                state=c["state"],
            )
            for c in board_data["cells"]
        ]
        board = Board(rows=board_data["rows"], cols=board_data["cols"], cells=cells)

        # Check if game is already finished
        if game_data["status"] in ("won", "lost"):
            raise GameFinished("Game already finished")

        # If first reveal, place mines
        if game_data["status"] == "new":
            rng = random.Random()
            # Place mines excluding the clicked cell
            mine_count = DIFFICULTY_MINES[game_data["difficulty"]]
            board = place_mines(board, count=mine_count, safe_cell=(row, col), rng=rng)
            # Calculate adjacent counts
            board = adjacent_counts(board)

        # Reveal the cell
        board = reveal(board, row, col)

        # Evaluate status
        status = evaluate_status(board)

        # Update status
        game_data["status"] = status

        # Convert board back to data format
        board_data = {
            "rows": board.rows,
            "cols": board.cols,
            "cells": [
                {
                    "row": c.row,
                    "col": c.col,
                    "has_mine": c.has_mine,
                    "adjacent": c.adjacent,
                    "state": c.state,
                }
                for c in board.cells
            ],
        }

        # Create updated game state
        updated_game = {
            "id": game_id,
            "difficulty": game_data["difficulty"],
            "status": status,
            "board": json.dumps(board_data),
        }

        # Persist
        self.persistence.save(updated_game)

        # Return the updated game state
        return {
            "id": game_id,
            "difficulty": game_data["difficulty"],
            "status": status,
            "board": board_data,
        }


class GameNotFound(Exception):  # noqa: N818
    """Raised when a game is not found."""

    pass  # noqa: N818


class GameFinished(Exception):  # noqa: N818
    """Raised when trying to reveal on a finished game."""

    pass  # noqa: N818


class InvalidMove(Exception):  # noqa: N818
    """Raised when making an invalid move (e.g. out of bounds)."""

    pass  # noqa: N818
