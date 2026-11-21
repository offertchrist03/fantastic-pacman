"""Immutable maze grid with wall and neighbour queries."""

from functools import lru_cache
from .direction import Direction, DirectionUtils
from .types import MazeGrid, Cell


class Maze:
    """A rectangular maze stored as a grid of wall bitmasks.

    Each cell is an int built from ``Direction`` flags, where a set bit
    means a wall on that side. The grid is copied into nested tuples, so
    it cannot be changed after construction.

    Attributes:
        height: Number of rows.
        width: Number of columns.
    """

    def __init__(self, grid: list[list[int]]) -> None:
        """Copy the grid and record its size.

        The width is taken from the first row, so all rows are assumed
        to have the same length (``validate_grid`` checks that).

        Args:
            grid: Rows of wall bitmasks.

        Raises:
            IndexError: If ``grid`` is empty.
        """
        self.height: int = len(grid)
        self.width: int = len(grid[0])
        self.__grid: MazeGrid = tuple(
            tuple(row)
            for row in grid
        )

    def in_bounds(self, x: int, y: int) -> bool:
        """Check that a cell position lies inside the maze.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if ``(x, y)`` is inside the grid.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, direction: Direction) -> bool:
        """Check for a wall on one side of a cell.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: Side of the cell to test.

        Returns:
            True if that side is walled.
        """
        return bool(self.__grid[y][x] & direction)

    def is_solid(self, x: int, y: int) -> bool:
        """Check whether a cell is walled on all four sides.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if the cell is fully walled (not walkable).
        """
        return self.__grid[y][x] == DirectionUtils.ALL

    @lru_cache(maxsize=None)
    def neighbors(self, x: int, y: int) -> tuple[Cell, ...]:
        """List the cells you can step to from a given cell.

        A neighbour counts when it is inside the grid and there is no
        wall between it and ``(x, y)``. Results are cached per
        ``(self, x, y)``.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            Positions of the reachable neighbouring cells.
        """
        res: list[Cell] = []
        for direction, (dx, dy) in DirectionUtils.DELTAS.items():
            nx, ny = dx + x, dy + y
            if self.in_bounds(nx, ny) and not self.has_wall(x, y, direction):
                res.append((nx, ny))

        return tuple(res)

    def open_cells(self) -> list[Cell]:
        """List every cell that is not fully walled.

        Returns:
            Positions of the walkable cells, row by row.
        """
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_solid(x, y)
        ]

    @property
    def grid(self) -> MazeGrid:
        """The read-only grid of wall bitmasks."""
        return self.__grid

    def display_grid(self) -> None:
        """Print the raw grid to stdout, one row per line.

        Values are shown as two-digit numbers (zero-padded) separated by
        a space.
        """
        for row in self.grid:
            for col in row:
                print(f"{'0' if col < 10 else ''}{col} ", end="")
            print()
