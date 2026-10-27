from ..models import LevelConfig
from ..cli import Reporter
from ..utils import MazeError
from .types import MazeGeneratorFunc
from .maze import Maze
from .validation import validate_grid, validate_playable
from mazegenerator import MazeGenerator


def default_generator(
    *,
    size: tuple[int, int],
    seed: int | None = None
) -> list[list[int]]:
    if seed:
        generator: MazeGenerator = MazeGenerator(
            size=size,
            perfect=False,
            seed=seed
        )
    else:
        generator: MazeGenerator = MazeGenerator(
            size=size,
            perfect=False
        )
    maze: list[list[int]] = generator.maze
    return maze


class MazeFactory:
    def __init__(
        self,
        generator: MazeGeneratorFunc | None = None
    ) -> None:
        self.__reporter: Reporter = Reporter("MazeFactory")
        self.__generator: MazeGeneratorFunc = (
            default_generator if generator is None
            else generator
        )

    def generate(self, level: LevelConfig) -> Maze:
        try:
            grid: list[list[int]] = self.__generator(
                size=(level.width, level.height),
                seed=level.seed
            )
            validate_grid(grid)
            maze: Maze = Maze(grid)
            validate_playable(maze)

        except MazeError as e:
            self.__reporter.error(e)
            raise MazeError("Level not Playable")

        return maze
