from ..entity import Entity, Position
from ...maze import Maze
from .pathfinder import Pathfinder


class Ghost(Entity):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        pathfinder: Pathfinder
    ) -> None:
        super().__init__(start_position, maze)
        self.__pathfinder: Pathfinder = pathfinder
