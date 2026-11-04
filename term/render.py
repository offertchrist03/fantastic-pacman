from pacman.cli import Reporter
from pacman.config import LevelConfig
from pacman.maze import MazeFactory, Maze
from pacman.maze.types import MazeGrid
from pacman.entities.entity import Entity

NORTH: int = 0b0001
EAST: int = 0b0010
SOUTH: int = 0b0100
WEST: int = 0b1000


WALL = "██"
WALL_WAY = "  "
ENTITY = "●●"

def expand_maze(maze: MazeGrid) -> list[list[int]]:
    if not maze or not maze[0]:
        return []

    height: int = len(maze)
    width: int = len(maze[0])

    clean: list[list[int]] = [
        [1] * (2 * width + 1)
        for _ in range(2 * height + 1)
    ]

    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            cy: int = 2 * y + 1
            cx: int = 2 * x + 1

            clean[cy][cx] = 0

            if not cell & NORTH:
                clean[cy - 1][cx] = 0
            if not cell & EAST:
                clean[cy][cx + 1] = 0
            if not cell & SOUTH:
                clean[cy + 1][cx] = 0
            if not cell & WEST:
                clean[cy][cx - 1] = 0

    return clean


def render_maze(
    maze: Maze,
    blinky: Entity | None = None,
    pinky: Entity | None = None,
    pacman: Entity | None = None
) -> None:

    grid = maze.grid
    expanded = expand_maze(grid)

    # Entity colors
    RESET = "\033[0m"
    BLINKY_COLOR = "\033[91m"
    PACMAN_COLOR = "\033[93m"
    PINKY_COLOR = "\033[36m"

    if blinky is not None:
        bx, by = blinky.position
        expanded[by * 2 + 1][bx * 2 + 1] = 2

    if pinky is not None:
        px, py = pinky.position
        expanded[py * 2 + 1][px * 2 + 1] = 4

    if pacman is not None:
        px, py = pacman.position
        expanded[py * 2 + 1][px * 2 + 1] = 3

    # Render
    for line in expanded:
        for cell in line:
            if cell == 1:
                print(WALL, end="")
            elif cell == 2:
                print(f"{BLINKY_COLOR}{ENTITY}{RESET}", end="")
            elif cell == 3:
                print(f"{PACMAN_COLOR}{ENTITY}{RESET}", end="")
            elif cell == 4:
                print(f"{PINKY_COLOR}{ENTITY}{RESET}", end="")
            else:
                print(WALL_WAY, end="")
        print()
