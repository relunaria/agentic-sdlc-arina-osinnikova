"""Game Engine module - game logic and state management."""

from collections import deque
from dataclasses import replace

from minesweeper.board_management import Board, Cell


class CannotFlagRevealedError(Exception):
    """Raised when a flag is toggled on a revealed cell."""


def reveal(board: Board, row: int, col: int) -> Board:
    """Reveal a cell on the board.

    If the cell has adjacent = 0 and no mine, it flood-fills all contiguous
    zero-adjacent cells using an iterative BFS queue (not recursion).

    Returns a new Board instance without mutating the input.
    """
    # Deep copy cells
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

    # Find the target cell
    target = next((c for c in cells if c.row == row and c.col == col), None)
    if target is None:
        return board

    # Reveal the target cell
    target.state = "revealed"

    # If adjacent > 0 or has_mine, no flood-fill needed
    if target.adjacent > 0 or target.has_mine:
        return Board(rows=board.rows, cols=board.cols, cells=cells)

    # BFS flood-fill for cells with adjacent = 0
    queue = deque([(row, col)])
    visited = {(row, col)}

    rows = board.rows
    cols = board.cols

    while queue:
        current_row, current_col = queue.popleft()

        # Find the cell
        current_cell = next(
            (c for c in cells if c.row == current_row and c.col == current_col), None
        )
        if current_cell is None:
            continue

        # Reveal the cell
        if current_cell.state == "hidden":
            current_cell.state = "revealed"

        # Only expand if this cell has adjacent = 0 and no mine
        if current_cell.adjacent > 0 or current_cell.has_mine:
            continue

        # Add neighbors to queue
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue

                neighbor_row = current_row + dr
                neighbor_col = current_col + dc

                if (
                    0 <= neighbor_row < rows
                    and 0 <= neighbor_col < cols
                    and (neighbor_row, neighbor_col) not in visited
                ):
                    visited.add((neighbor_row, neighbor_col))
                    queue.append((neighbor_row, neighbor_col))

    return Board(rows=board.rows, cols=board.cols, cells=cells)


def evaluate_status(board: Board) -> str:
    """Evaluate the game status after a reveal.

    Returns "won" if all non-mine cells are revealed,
    "lost" if any mine cell is revealed,
    "in_progress" otherwise.
    """
    # Check if any mine is revealed
    for cell in board.cells:
        if cell.has_mine and cell.state == "revealed":
            return "lost"

    # Check if all non-mine cells are revealed
    for cell in board.cells:
        if not cell.has_mine and cell.state != "revealed":
            return "in_progress"

    return "won"


def toggle_flag(board: Board, row: int, col: int) -> Board:
    """Toggle a flag on a cell. Returns a new Board without mutating the input."""
    cells = [replace(c) for c in board.cells]
    for cell in cells:
        if (cell.row, cell.col) == (row, col):
            if cell.state == "revealed":
                raise CannotFlagRevealedError((row, col))
            cell.state = "hidden" if cell.state == "flagged" else "flagged"
    return Board(rows=board.rows, cols=board.cols, cells=cells)
