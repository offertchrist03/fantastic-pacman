from enum import Enum, auto
from ..entity import Position
from ...maze import Maze, DirectionUtils


class GhostState(Enum):
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()
