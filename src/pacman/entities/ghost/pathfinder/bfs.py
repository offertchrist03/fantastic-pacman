"""Breadth-first search pathfinder on the maze grid."""

from collections import deque
from .pathfinder import Pathfinder
from ...entity import Position
from ....maze import Maze
from ....utils import AlgoError


class BFS(Pathfinder):
    """Breadth-first search: shortest path when every step costs 1."""

    def find_path(
        self,
        maze: Maze,
        start: Position,
        goal: Position,
        invalid_move: set[Position] | None = None
    ) -> list[Position]:
        """Find a shortest path from ``start`` to ``goal``.

        Args:
            maze: Maze to search.
            start: Cell the path starts from.
            goal: Cell the path must reach.
            invalid_move: Cells the search must not step on.

        Returns:
            The cells from ``start`` to ``goal``, both included.

        Raises:
            IndexError: If ``goal`` cannot be reached. The loop condition
                ``queue is not None`` is always true, so the search keeps
                popping from the queue after it runs dry.
        """
        visited: set[Position] = {start}
        distance: dict[Position, int] = {start: 0}
        parents: dict[Position, Position | None] = {start: None}
        queue: deque[Position] = deque([start])

        while queue:
            current: Position = queue.popleft()

            if current == goal:
                return self.__reconstruct_path(parents, goal)

            for neighbor in maze.neighbors(*current):
                if invalid_move is not None and neighbor in invalid_move:
                    continue
                if neighbor not in visited:
                    visited.add(neighbor)
                    distance[neighbor] = distance[current] + 1
                    parents[neighbor] = current
                    queue.append(neighbor)
        raise AlgoError("No valid path found")

    def __reconstruct_path(
        self,
        parents: dict[Position, Position | None],
        pos: Position
    ) -> list[Position]:
        """Rebuild the path by following the parent links backwards.

        Args:
            parents: Parent of each visited cell.
            pos: Cell to walk back from (the goal).

        Returns:
            The path from the start cell to ``pos``, both included.
        """
        path: list[Position] = []
        node: Position | None = pos

        while node:
            path.append(node)
            node = parents[node]

        path.reverse()
        return path
