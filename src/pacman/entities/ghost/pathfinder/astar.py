import heapq
from math import inf
from .pathfinder import Pathfinder
from ...entity import Position
from ....maze import Maze
from ....utils import AlgoError


def manhattan_distance(x: Position, y: Position) -> float:
    return (
        abs(x[0] - y[0])
        + abs(x[1] - y[1])
    )


class AStar(Pathfinder):
    def find_path(
        self,
        maze: Maze,
        start: Position,
        goal: Position,
        invalid_move: set[Position] | None = None
    ) -> list[Position]:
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
        path: list[Position] = []
        node: Position | None = pos

        while node is not None:
            path.append(node)
            node = parents[node]

        path.reverse()
        return path
