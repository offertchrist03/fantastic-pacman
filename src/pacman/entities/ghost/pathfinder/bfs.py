from collections import deque
from .pathfinder import Pathfinder
from ...entity import Position
from ....maze import Maze
from ....utils import EntityError


class BFS(Pathfinder):
    def find_path(
        self,
        maze: Maze,
        start: Position,
        goal: Position,
        invalid_move: set[Position] | None = None
    ) -> list[Position]:
        visited: set[Position] = {start}
        distance: dict[Position, int] = {start: 0}
        parents: dict[Position, Position | None] = {start: None}
        queue: deque[Position] = deque([start])

        while queue is not None:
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
        return []

    def __reconstruct_path(
        self,
        parents: dict[Position, Position | None],
        pos: Position
    ) -> list[Position]:
        path: list[Position] = []
        node: Position | None = pos

        while node:
            path.append(node)
            node = parents[node]

        path.reverse()
        return path
