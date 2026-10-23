from mazegenerator import MazeGenerator
from ..models import LevelConfig
from .types import MazeGeneratorFunc, MazeGrid
from .adapter import default_generator


class MazeGen:
    def __init__(
        self,
        generator: MazeGeneratorFunc | None = None
    ) -> None:
        self.__generator: MazeGeneratorFunc = (
            default_generator if generator is None
            else generator
        )

    def generate(self, level: LevelConfig) -> MazeGrid:
        maze = self.__generator(
            size=(level.width, level.height),
            seed=level.seed
        )
        return maze
