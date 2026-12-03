"""API Layer - FastAPI routers and endpoints."""

import os
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from minesweeper.game_session import GameSession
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


@app.post("/games", status_code=201)
def create_game(
    request: CreateGameRequest,
    session: Annotated[GameSession, Depends(get_game_session)],
):
    """Create a new game with the specified difficulty."""
    game = session.create_game(request.difficulty)

    # Map domain model to DTO (ADR-005: no mine/adjacent fields exposed)
    board_dto = {
        "rows": game["board"]["rows"],
        "cols": game["board"]["cols"],
        "cells": [
            {"row": cell["row"], "col": cell["col"], "state": cell["state"]}
            for cell in game["board"]["cells"]
        ],
    }

    return {
        "id": game["id"],
        "difficulty": game["difficulty"],
        "status": game["status"],
        "board": board_dto,
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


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
