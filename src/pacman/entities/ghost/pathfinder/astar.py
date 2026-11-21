"""A* pathfinder on the maze grid, using the Manhattan distance."""

import heapq
from math import inf
from .pathfinder import Pathfinder
from ...entity import Position
from ....maze import Maze
from ....utils import AlgoError


def manhattan_distance(x: Position, y: Position) -> float:
    """Compute the Manhattan distance between two cells.

    Args:
        x: First cell.
        y: Second cell.

    Returns:
        The sum of the horizontal and vertical gaps.
    """
    return (
        abs(x[0] - y[0])
        + abs(x[1] - y[1])
    )


class AStar(Pathfinder):
    """A* search. Every step costs 1, the heuristic is Manhattan."""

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
            start: Cell the path starts from. It must be an open cell.
            goal: Cell the path must reach. It must be an open cell.
            invalid_move: Cells the search must not step on.

        Returns:
            The cells from ``start`` to ``goal``, both included.

        Raises:
            AlgoError: If ``start`` or ``goal`` is not an open cell, or
                if no path exists.
        """
        g_score, f_score, parents = self.__data_init(maze, start, goal)

        open_set: list[tuple[float, Position]] = []
        heapq.heappush(
            open_set,
            (f_score[start], start)
        )

        while open_set:
            f, current = heapq.heappop(open_set)
            if current == goal:
                return self.__reconstruct_path(parents, goal)

            if f > f_score[current]:
                continue

            for neighbor in maze.neighbors(*current):
                if invalid_move and neighbor in invalid_move:
                    continue
                tentative_g: float = g_score[current] + 1
                if tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    parents[neighbor] = current
                    f_score[neighbor] = tentative_g + \
                        manhattan_distance(neighbor, goal)
                    heapq.heappush(
                        open_set,
                        (f_score[neighbor], neighbor)
                    )

        raise AlgoError("No valid path found")

    def __data_init(
        self,
        maze: Maze,
        start: Position,
        goal: Position
    ) -> tuple[
        dict[Position, float],
        dict[Position, float],
        dict[Position, Position | None]
    ]:
        """Prepare the score tables and parent links of the search.

        Every open cell starts with an infinite score and no parent. The
        start cell gets a cost of 0.

        Args:
            maze: Maze to search.
            start: Cell the path starts from.
            goal: Cell the path must reach.

        Returns:
            The ``g_score``, ``f_score`` and ``parents`` tables.

        Raises:
            AlgoError: If ``start`` or ``goal`` is not an open cell.
        """
        open_cells: set[Position] = set(maze.open_cells())
        g_score: dict[Position, float] = {
            cell: inf
            for cell in open_cells
        }
        f_score: dict[Position, float] = {
            cell: inf
            for cell in open_cells
        }
        parents: dict[Position, Position | None] = {
            cell: None
            for cell in open_cells
        }

        if start not in g_score:
            raise AlgoError(f"Invalid start Position: {start!r}")
        if goal not in g_score:
            raise AlgoError(f"Invalid goal Position: {goal!r}")

        g_score[start] = 0
        f_score[start] = manhattan_distance(start, goal)

        return g_score, f_score, parents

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

        while node is not None:
            path.append(node)
            node = parents[node]

        path.reverse()
        return path
