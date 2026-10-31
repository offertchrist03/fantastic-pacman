from abc import ABC, abstractmethod
from ....maze import Maze
from ...entity import Position


class Pathfinder(ABC):
    @abstractmethod
    def find_path(
        self,
        maze: Maze,
        start: Position,
        goal: Position
    ) -> list[Position]:
        ...
