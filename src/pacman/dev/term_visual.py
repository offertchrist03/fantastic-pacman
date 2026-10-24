from ..cli import Reporter
from ..models import LevelConfig
from ..maze import MazeGen

NORTH: int = 0b0001
EAST: int = 0b0010
SOUTH: int = 0b0100
WEST: int = 0b1000


def expand_maze(maze: list[list[int]]) -> list[list[int]]:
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


class TermVisual:
    def __init__(self) -> None:
        self.__reporter: Reporter = Reporter("TermVisual")

    def render(self, level: LevelConfig | None = None) -> None:
        self.__reporter.info("\n\n")

        maze: list[str] = [
           "D3D1395551155555515539513",
           "9696AC553AC5539396D52A92A",
           "C383C553EC397C6A8553AC442",
           "BAE8393C53AC153AC57A8553A",
           "8696C6C17C696D6C55128396A",
           "A905513C5156953917AAAC692",
           "A8693EC3969547C2C3AAC396A",
           "AA96C556C545393A96AC3AA96",
           "AEA955155553EAAE83816AEC3",
           "C56E93C5395456C542AA94552",
           "95556C13A87FBFFF92C683B96",
           "81151146AEF9057FC0556C6C3",
           "AAE96A956FD6AFFF969553956",
           "AC3A946BFFFFAFD52BAD3AC3B",
           "A96C6938793FAFFFC2A92C3AA",
           "EA9556A856C5451556C683C6A",
           "96A9552C11511785539540556",
           "A96C552D283841697AC514153",
           "AA915143AC6A96B83C17C387A",
           "816AC296917AAC457C15786AA",
           "82BC3AAD6C52C55553853A96E",
           "AC43AAA9513C55393A8786C53",
           "A916AAC6B86953C6EC43C5792",
           "C6C56C556C547C5555545556E",
        ]
        clean: list[list[int]] = [
            [
                int(c, 16)
                for c in line
            ]
            for line in maze
        ]

        expanded = expand_maze(clean)
        for line in expanded:
            for cell in line:
                if cell == 1:
                    print("██", end="")
                else:
                    print("  ", end="")
            print()
