"""Board Management module - grid creation, mine placement, adjacent counts."""

import random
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


def place_mines(
    board: Board, count: int, safe_cell: tuple[int, int], rng: random.Random
) -> Board:
    """Place mines on the board, excluding the safe cell.

    Returns a new Board instance without mutating the input.
    """
    cells = [
        Cell(
            row=c.row,
            col=c.col,
            has_mine=c.has_mine,
            adjacent=c.adjacent,
            state=c.state,
        )
        for c in board.cells
    ]

    # Get all positions except the safe cell
    positions = [(c.row, c.col) for c in cells if (c.row, c.col) != safe_cell]

    # Select random positions for mines
    mine_positions = rng.sample(positions, count)

    # Place mines
    for cell in cells:
        if (cell.row, cell.col) in mine_positions:
            cell.has_mine = True

    return Board(rows=board.rows, cols=board.cols, cells=cells)


def adjacent_counts(board: Board) -> Board:
    """Calculate adjacent mine counts for all non-mine cells.

    Returns a new Board instance without mutating the input.
    """
    cells = [
        Cell(
            row=c.row,
            col=c.col,
            has_mine=c.has_mine,
            adjacent=c.adjacent,
            state=c.state,
        )
        for c in board.cells
    ]

    rows = board.rows
    cols = board.cols

    # For each cell, count adjacent mines
    for cell in cells:
        if not cell.has_mine:
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    neighbor_row = cell.row + dr
                    neighbor_col = cell.col + dc
                    if 0 <= neighbor_row < rows and 0 <= neighbor_col < cols:
                        # Find the neighbor cell
                        for c in cells:
                            if (
                                c.row == neighbor_row
                                and c.col == neighbor_col
                                and c.has_mine
                            ):
                                count += 1
                                break
            cell.adjacent = count

    return Board(rows=board.rows, cols=board.cols, cells=cells)
