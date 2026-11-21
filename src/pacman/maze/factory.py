"""Builds playable mazes from the assigned maze generator package."""

from ..config import LevelConfig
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
    """Generate a non-perfect maze with the external ``MazeGenerator``.

    A falsy seed (None or 0) means no seed is passed, so the maze is
    random.

    Args:
        size: Maze width and height, in cells.
        seed: Seed for a reproducible maze.

    Returns:
        The grid of wall bitmasks produced by the generator.
    """
    if seed:
        generator: MazeGenerator = MazeGenerator(
            size=size,
            perfect=False,
            seed=seed
        )
    else:
        generator = MazeGenerator(
            size=size,
            perfect=False
        )
    maze: list[list[int]] = generator.maze
    return maze


class MazeFactory:
    """Creates validated ``Maze`` objects for the game levels."""

    def __init__(
        self,
        generator: MazeGeneratorFunc | None = None
    ) -> None:
        """Set up the factory.

        Args:
            generator: Function that builds a raw grid from a size and a
                seed. Defaults to ``default_generator``.
        """
        self.__reporter: Reporter = Reporter("MazeFactory")
        self.__generator: MazeGeneratorFunc = (
            default_generator if generator is None
            else generator
        )

    def generate(self, level: LevelConfig) -> Maze:
        """Generate and validate the maze of one level.

        The raw grid is checked first, then the ``Maze`` built from it
        is checked for playability. The underlying error is logged
        before a generic one is raised.

        Args:
            level: Level settings (width, height and seed).

        Returns:
            A validated, playable maze.

        Raises:
            MazeError: If the grid or the maze fails validation.
        """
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
