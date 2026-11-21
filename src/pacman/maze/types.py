"""Type aliases and protocols shared by the maze package."""

from typing import Protocol

type MazeGrid = tuple[tuple[int, ...], ...]
type Cell = tuple[int, int]


class MazeGeneratorFunc(Protocol):
    """Signature every maze generator function must follow."""

    def __call__(
        self,
        *,
        size: tuple[int, int],
        seed: int | None
    ) -> list[list[int]]:
        """Generate a raw maze grid.

        Args:
            size: Maze width and height, in cells.
            seed: Seed for a reproducible maze, or None for a random one.

        Returns:
            Rows of wall bitmasks.
        """
        ...
