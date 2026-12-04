"""API Layer - FastAPI routers and endpoints."""

import logging
import os
import re
import sys
import time
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from minesweeper.game_engine import CannotFlagRevealedError
from minesweeper.game_session import (
    GameFinished,
    GameNotFound,
    GameSession,
    InvalidMove,
)
from minesweeper.persistence import GameRepository

app = FastAPI(title="Minesweeper API")

# CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


access_logger = logging.getLogger("minesweeper.access")
if not access_logger.handlers:
    access_logger.addHandler(logging.StreamHandler(sys.stdout))
    access_logger.setLevel(logging.INFO)

GAME_ID_IN_PATH = re.compile(r"^/games/([^/]+)")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Structured request log (§8.6): one line per request, game_id on game routes."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    parts = [
        f"method={request.method}",
        f"path={request.url.path}",
        f"status={response.status_code}",
        f"duration_ms={duration_ms:.1f}",
    ]
    match = GAME_ID_IN_PATH.match(request.url.path)
    if match:
        parts.append(f"game_id={match.group(1)}")
    access_logger.info(" ".join(parts))
    return response


def get_repository():
    """Dependency to get the GameRepository."""
    db_path = os.environ.get("DATABASE_PATH", "./games.db")
    return GameRepository(db_path)


def get_game_session(repo: Annotated[GameRepository, Depends(get_repository)]):
    """Dependency to get the GameSession."""
    return GameSession(repo)


class CreateGameRequest(BaseModel):
    """Request model for creating a new game."""

    difficulty: Literal["Beginner", "Intermediate", "Expert"]


class RevealRequest(BaseModel):
    """Request model for revealing a cell."""

    row: int
    col: int


def _map_board_to_dto(board_data: dict, status: str) -> dict:
    """Map domain board model to DTO (ADR-005: control mine/adjacent exposure).

    Hidden cells: row, col, state only.
    Revealed cells: add adjacent.
    has_mine: only on cells when status is won or lost.
    """
    cells_dto = []
    for cell in board_data["cells"]:
        cell_dto = {
            "row": cell["row"],
            "col": cell["col"],
            "state": cell["state"],
        }
        # Add adjacent for revealed cells
        if cell["state"] == "revealed":
            cell_dto["adjacent"] = cell["adjacent"]
        # Add has_mine only when game is won or lost
        if status in ("won", "lost") and cell["has_mine"]:
            cell_dto["has_mine"] = True
        cells_dto.append(cell_dto)

    return {
        "rows": board_data["rows"],
        "cols": board_data["cols"],
        "cells": cells_dto,
    }


def _map_game_to_dto(game: dict) -> dict:
    """Map game state domain model to response DTO."""
    return {
        "id": game["id"],
        "difficulty": game["difficulty"],
        "status": game["status"],
        "board": _map_board_to_dto(game["board"], game["status"]),
    }


@app.post("/games", status_code=201)
def create_game(
    request: CreateGameRequest,
    session: Annotated[GameSession, Depends(get_game_session)],
):
    """Create a new game with the specified difficulty."""
    game = session.create_game(request.difficulty)
    return _map_game_to_dto(game)


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/games/{game_id}")
def get_game(
    game_id: str,
    session: Annotated[GameSession, Depends(get_game_session)],
):
    try:
        game = session.get_game(game_id)
    except GameNotFound as e:
        raise HTTPException(status_code=404, detail="Game not found") from e
    return _map_game_to_dto(game)


@app.post("/games/{game_id}/flag", status_code=200)
def flag_cell(
    game_id: str,
    request: RevealRequest,
    session: Annotated[GameSession, Depends(get_game_session)],
):
    """Toggle a flag on a cell."""
    try:
        game = session.toggle_flag(game_id, request.row, request.col)
    except GameNotFound as e:
        raise HTTPException(status_code=404, detail="Game not found") from e
    except GameFinished as e:
        raise HTTPException(status_code=409, detail="Game already finished") from e
    except InvalidMove as e:
        raise HTTPException(status_code=422, detail="Invalid coordinates") from e
    except CannotFlagRevealedError as e:
        raise HTTPException(
            status_code=422, detail="Cannot flag a revealed cell"
        ) from e
    return _map_game_to_dto(game)


@app.post("/games/{game_id}/reveal", status_code=200)
def reveal_cell(
    game_id: str,
    request: RevealRequest,
    session: Annotated[GameSession, Depends(get_game_session)],
):
    """Reveal a cell on the game board."""
    try:
        # Validate coordinates are within reasonable bounds (negative check)
        if request.row < 0 or request.col < 0:
            raise HTTPException(status_code=422, detail="Invalid coordinates")

        game = session.reveal(game_id, request.row, request.col)
        return _map_game_to_dto(game)
    except GameNotFound as e:
        raise HTTPException(status_code=404, detail="Game not found") from e
    except GameFinished as e:
        raise HTTPException(status_code=409, detail="Game already finished") from e
    except InvalidMove as e:
        raise HTTPException(status_code=422, detail="Invalid coordinates") from e
    except Exception as e:
        # Check if it's another type of invalid move
        if "Invalid coordinates" in str(e) or "out of bounds" in str(e):
            raise HTTPException(status_code=422, detail="Invalid coordinates") from e
        raise


# Static files serving for React app
STATIC_DIR = os.environ.get("STATIC_DIR")

if STATIC_DIR:
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    # Mount assets directory with correct content types
    assets_dir = os.path.join(STATIC_DIR, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def catch_all(request: Request):
        """SPA fallback: return index.html for any unknown route."""
        # Check if file exists in STATIC_DIR (for assets not under /assets path)
        requested_path = os.path.join(STATIC_DIR, os.path.basename(request.url.path))
        if os.path.isfile(requested_path):
            return FileResponse(requested_path)

        # Otherwise return index.html for SPA routes
        index_file = os.path.join(STATIC_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"detail": "Not found"}
