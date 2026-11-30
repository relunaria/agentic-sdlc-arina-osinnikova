"""API Layer - FastAPI routers and endpoints."""

import os
from typing import Annotated, Literal

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
