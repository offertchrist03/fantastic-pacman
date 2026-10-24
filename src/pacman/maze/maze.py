from ..models import LevelConfig
from .types import MazeGeneratorFunc, MazeGrid
from mazegenerator import MazeGenerator


def default_generator(
    *,
    size: tuple[int, int],
    seed: int | None = None
) -> MazeGrid:
    seed = seed if seed is not None else 0
    generator: MazeGenerator = MazeGenerator(
        size=size,
        perfect=False,
        seed=seed
    )
    maze: MazeGrid = generator.maze
    return maze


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
