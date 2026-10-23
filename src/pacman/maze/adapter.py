from .types import MazeGrid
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
