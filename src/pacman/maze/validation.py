"""Checks that a generated maze is well-formed and playable."""

from collections import deque
from ..utils import MazeError
from .direction import DirectionUtils
from .maze import Maze
from .types import Cell


def validate_grid(grid: list[list[int]]) -> None:
    """Validate the raw grid representation.

    Args:
        grid: Rows of wall bitmasks to check.

    Raises:
        MazeError: If the grid is empty, the rows have different
            lengths, or a cell value uses bits outside the four wall
            flags.
    """
    if not grid or not grid[0]:
        raise MazeError("Empty maze")

    if any(len(row) != len(grid[0]) for row in grid):
        raise MazeError("Rows have different lengths")

    for row in grid:
        for cell in row:
            if not DirectionUtils.is_valid_mask(cell):
                raise MazeError("Invalid cell mask")


def _find_loop_bfs(maze: Maze, start: Cell) -> dict[Cell, int]:
    """Run a breadth-first search over the open cells.

    Args:
        maze: Maze to explore.
        start: Cell to start from.

    Returns:
        Number of steps from ``start`` to every reachable cell
        (``start`` itself is 0).
    """
    dist: dict[Cell, int] = {start: 0}
    queue: deque[Cell] = deque([start])

    while queue:
        cell: Cell = queue.popleft()
        for nxt in maze.neighbors(*cell):
            if nxt not in dist:
                dist[nxt] = dist[cell] + 1
                queue.append(nxt)

    return dist


def validate_playable(maze: Maze) -> None:
    """Validate the gameplay requirements of a maze.

    Args:
        maze: Maze to check.

    Raises:
        MazeError: If the maze has fewer than 9 open cells, has a wall
            that is not mirrored by the neighbouring cell, has an open
            border, has open cells that cannot be reached from the
            others, or does not have enough loops.
    """
    cells: list[Cell] = maze.open_cells()
    if len(cells) < 9:
        raise MazeError("Fewer than 9 open cells")

    edges: int = 0
    dead_ends: int = 0
    for x, y in cells:
        neighbors: list[Cell] = list(maze.neighbors(x, y))
        edges += len(neighbors)
        if len(neighbors) == 1:
            dead_ends += 1

        for nx, ny in neighbors:
            if (x, y) not in maze.neighbors(nx, ny):
                raise MazeError("Asymetric wall found in maze.")

        for direction, (dx, dy) in DirectionUtils.DELTAS.items():
            if (
                not maze.in_bounds(x + dx, y + dy) and not
                maze.has_wall(x, y, direction)
            ):
                raise MazeError(f"Open border found in maze at {(x, y)}.")

    edges //= 2
    reach: dict[Cell, int] = _find_loop_bfs(maze, cells[0])
    if len(reach) != len(cells):
        raise MazeError(f"{len(cells) - len(reach)} open cells unreachable")
    loops: int = edges - len(cells) - 1
    if loops < 1:
        raise MazeError(
            "Maze have no loop, not playable for Pacman, no escape"
        )
