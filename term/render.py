from pacman.maze import MazeGrid
from pacman.entities.entity import Entity  # Adjust to your actual module


def render_maze(
    maze: MazeGrid,
    blinky: Entity,
    pacman: Entity,
) -> None:
    height = len(maze)
    width = len(maze[0])

    canvas = [
        [" "] * (width * 3 + 1)
        for _ in range(height * 3 + 1)
    ]

    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            cy, cx = y * 3, x * 3

            if cell & 0x1:
                canvas[cy][cx + 1:cx + 3] = ["█", "█"]

            if cell & 0x2:
                canvas[cy + 1][cx + 3] = "█"
                canvas[cy + 2][cx + 3] = "█"

            if cell & 0x4:
                canvas[cy + 3][cx + 1:cx + 3] = ["█", "█"]

            if cell & 0x8:
                canvas[cy + 1][cx] = "█"
                canvas[cy + 2][cx] = "█"

    for y in range(height + 1):
        for x in range(width + 1):
            canvas[y * 3][x * 3] = "█"

    # Draw entities
    bx, by = blinky.position
    px, py = pacman.position

    canvas[by * 3 + 1][bx * 3 + 1] = "B"
    canvas[py * 3 + 1][px * 3 + 1] = "P"

    # Render with colors
    RESET = "\033[0m"
    WALL = "\033[97m"
    BLINKY = "\033[91m"
    PACMAN = "\033[93m"

    for row in canvas:
        print(
            "".join(
                f"{BLINKY}{c}{RESET}" if c == "B"
                else f"{PACMAN}{c}{RESET}" if c == "P"
                else f"{WALL}{c}{RESET}" if c == "█"
                else c
                for c in row
            )
        )
