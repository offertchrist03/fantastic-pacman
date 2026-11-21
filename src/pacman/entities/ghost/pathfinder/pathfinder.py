"""Abstract interface shared by the ghost pathfinding algorithms."""

from abc import ABC, abstractmethod
from ....maze import Maze
from ...entity import Position


class Pathfinder(ABC):
    """Base class of every pathfinding algorithm used by the ghosts."""

    @abstractmethod
    def find_path(
        self,
        maze: Maze,
        start: Position,
        goal: Position,
        invalid_move: set[Position] | None = None
    ) -> list[Position]:
        """Find a path between two cells of the maze.

        Implementations do not report an unreachable goal the same way:
        ``AStar`` raises ``AlgoError`` while ``BFS`` is meant to return
        an empty list.

        Args:
            maze: Maze to search.
            start: Cell the path starts from.
            goal: Cell the path must reach.
            invalid_move: Cells the path must not go through.

        Returns:
            The cells from ``start`` to ``goal``, both included.
        """
        ...
