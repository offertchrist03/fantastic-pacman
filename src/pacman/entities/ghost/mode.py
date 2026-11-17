from enum import Enum, auto
from ..entity import Position
from ...maze import Maze, DirectionUtils


class GhostState(Enum):
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


def find_patrol_path(
    pos: Position,
    maze: Maze,
    blocked: tuple[Position, ...] | None = None
) -> tuple[Position, ...]:
    possible: list[Position] = []
    for direction, delta in DirectionUtils.DELTAS.items():
        if not maze.has_wall(*pos, direction) and not maze.is_solid(*pos):
            nx, ny = pos[0] + delta[0], pos[1] + delta[1]
            if blocked is not None and (nx, ny) in blocked:
                continue
            possible.append((nx, ny))
    return tuple(possible)
