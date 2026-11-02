from pacman.maze import MazeGrid


# def render_maze(maze: MazeGrid) -> None:
#     height = len(maze)
#     width = len(maze[0])
#
#     canvas = [
#         [" "] * (width * 3 + 1)
#         for _ in range(height * 3 + 1)
#     ]
#
#     for y, row in enumerate(maze):
#         for x, cell in enumerate(row):
#             cy = y * 3
#             cx = x * 3
#
#             # North
#             if cell & 0x1:
#                 for dx in range(1, 3):
#                     canvas[cy][cx + dx] = "█"
#
#             # East
#             if cell & 0x2:
#                 for dy in range(1, 3):
#                     canvas[cy + dy][cx + 3] = "█"
#
#             # South
#             if cell & 0x4:
#                 for dx in range(1, 3):
#                     canvas[cy + 3][cx + dx] = "█"
#
#             # West
#             if cell & 0x8:
#                 for dy in range(1, 3):
#                     canvas[cy + dy][cx] = "█"
#
#     # Fill wall intersections
#     for y in range(height + 1):
#         for x in range(width + 1):
#             cy = y * 3
#             cx = x * 3
#
#             canvas[cy][cx] = "█"
#
#     for row in canvas:
#         print("".join(row))

def render_maze(
    maze: MazeGrid,
    path: list[tuple[int, int]] | None = None,
) -> None:
    height = len(maze)
    width = len(maze[0])

    RESET = "\033[0m"
    WALL = "\033[97m"
    PATH = "\033[93m"

    path_set = set(path or [])

    canvas = [
        [" "] * (width * 3 + 1)
        for _ in range(height * 3 + 1)
    ]

    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            cy, cx = y * 3, x * 3

            if cell & 0x1:
                canvas[cy][cx + 1] = "█"
                canvas[cy][cx + 2] = "█"

            if cell & 0x2:
                canvas[cy + 1][cx + 3] = "█"
                canvas[cy + 2][cx + 3] = "█"

            if cell & 0x4:
                canvas[cy + 3][cx + 1] = "█"
                canvas[cy + 3][cx + 2] = "█"

            if cell & 0x8:
                canvas[cy + 1][cx] = "█"
                canvas[cy + 2][cx] = "█"

            # Draw path inside the cell
            if (x, y) in path_set:
                canvas[cy + 1][cx + 1] = "●"
                canvas[cy + 1][cx + 2] = "●"
                canvas[cy + 2][cx + 1] = "●"
                canvas[cy + 2][cx + 2] = "●"

    # Render intersections
    for y in range(height + 1):
        for x in range(width + 1):
            canvas[y * 3][x * 3] = "█"

    for row in canvas:
        print(
            "".join(
                f"{PATH}{char}{RESET}" if char == "●"
                else f"{WALL}{char}{RESET}" if char == "█"
                else char
                for char in row
            )
        )
