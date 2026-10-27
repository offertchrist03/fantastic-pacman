from ..utils import MazeError
from .adapter import Direction, DirectionUtils
from .types import MazeGrid, Cell


def evaluate(grid: list[list[int]]) -> None:
    if not grid or not grid[0]:
        raise MazeError("Empty maze")

    if any(len(row) != len(grid[0]) for row in grid):
        raise MazeError("Rows have different lengths")

    for row in grid:
        for cell in row:
            if not DirectionUtils.is_valid_mask(cell):
                raise MazeError("Invalid cell mask")


class Maze:
    def __init__(self, grid: list[list[int]]) -> None:
        evaluate(grid)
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

    def neighbor(self, x: int, y: int) -> list[Cell]:
        res: list[Cell] = []
        for direction, (dx, dy) in DirectionUtils.DELTAS.items():
            nx, ny = dx + x, dy + y
            if self.in_bounds(nx, ny) and not self.has_wall(x, y, direction):
                res.append((nx, ny))

        return res

    def open_cells(self) -> list[Cell]:
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_solid(x, y)
        ]
