"""Board Management module - grid creation, mine placement, adjacent counts."""

from dataclasses import dataclass


@dataclass
class Cell:
    """Represents a single cell on the Minesweeper board."""

    row: int
    col: int
    has_mine: bool = False
    adjacent: int = 0
    state: str = "hidden"


@dataclass
class Board:
    """Represents the game board."""

    rows: int
    cols: int
    cells: list[Cell]


def create_empty(rows: int, cols: int) -> Board:
    """Create an empty board with all cells hidden and no mines."""
    cells = []
    for row in range(rows):
        for col in range(cols):
            cells.append(Cell(row=row, col=col))
    return Board(rows=rows, cols=cols, cells=cells)
