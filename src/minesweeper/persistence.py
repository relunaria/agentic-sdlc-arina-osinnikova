"""Persistence module - repository over SQLite."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any


class GameRepository:
    """Repository for persisting game state to SQLite."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the database schema."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS games (
                    id TEXT PRIMARY KEY,
                    difficulty TEXT NOT NULL,
                    board TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT
                )
                """
            )
            conn.commit()

    @contextmanager
    def _get_connection(self) -> Any:
        """Get a database connection with proper context management."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def save(self, game: dict[str, Any]) -> None:
        """Save a game to the database."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO games (id, difficulty, board, status)
                VALUES (?, ?, ?, ?)
                """,
                (game["id"], game["difficulty"], game["board"], game["status"]),
            )

    def load(self, game_id: str) -> dict[str, Any] | None:
        """Load a game from the database by id."""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT id, difficulty, board, status FROM games WHERE id = ?",
                (game_id,),
            ).fetchone()
            if row:
                return {
                    "id": row["id"],
                    "difficulty": row["difficulty"],
                    "board": row["board"],
                    "status": row["status"],
                }
            return None
