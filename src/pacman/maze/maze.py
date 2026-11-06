from functools import lru_cache
from .direction import Direction, DirectionUtils
from .types import MazeGrid, Cell


class Maze:
    def __init__(self, grid: list[list[int]]) -> None:
        self.height: int = len(grid)
        self.width: int = len(grid[0])
        self.__grid: MazeGrid = tuple(
            tuple(row)
            for row in grid
        )

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, direction: Direction) -> bool:
        return bool(self.__grid[y][x] & direction)

    def is_solid(self, x: int, y: int) -> bool:
        return self.__grid[y][x] == DirectionUtils.ALL

    @lru_cache(maxsize=None)
    def neighbors(self, x: int, y: int) -> tuple[Cell,...]:
        res: list[Cell] = []
        for direction, (dx, dy) in DirectionUtils.DELTAS.items():
            nx, ny = dx + x, dy + y
            if self.in_bounds(nx, ny) and not self.has_wall(x, y, direction):
                res.append((nx, ny))

        return tuple(res)

    def open_cells(self) -> list[Cell]:
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_solid(x, y)
        ]

    @property
    def grid(self) -> MazeGrid:
        return self.__grid

    def display_grid(self) -> None:
        for row in self.grid:
            for col in row:
                print(f"{'0' if col < 10 else ''}{col} ", end="")
            print()

    def term_maze(self) -> None:
        from term.render import render_maze
        render_maze(self)
