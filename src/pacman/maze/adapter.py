from .types import MazeGrid, MazeGeneratorFunc
from mazegenerator import MazeGenerator


def default_generator(
    *,
    size: tuple[int, int],
    seed: int | None = None
) -> list[list[int]]:
    seed = seed if seed is not None else 0
    generator: MazeGenerator = MazeGenerator(
        size=size,
        perfect=False,
        seed=seed
    )
    return generator.maze
