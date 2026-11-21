"""Ghost states and a helper that looks up walkable neighbour cells."""

from enum import Enum, auto
from ..entity import Position
from ...maze import Maze, DirectionUtils


class GhostState(Enum):
    """State of a ghost.

    Attributes:
        SCATTER: Patrolling around its home area.
        CHASE: Hunting Pac-Man.
        FRIGHTENED: Edible and wandering randomly.
        EATEN: Eyes heading back to the house.
    """

    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


def find_patrol_path(
    pos: Position,
    maze: Maze,
    blocked: tuple[Position, ...] | None = None
) -> tuple[Position, ...]:
    """List the cells next to ``pos`` that can be walked to.

    A neighbour is kept when there is no wall between it and ``pos``
    and it is not in ``blocked``. A solid ``pos`` gives an empty
    result. Bounds are not checked: the outer walls of the maze are
    relied on.

    Args:
        pos: Cell to look around.
        maze: Maze containing the cell.
        blocked: Cells to leave out of the result.

    Returns:
        The reachable neighbouring cells.
    """
    possible: list[Position] = []
    for direction, delta in DirectionUtils.DELTAS.items():
        if not maze.has_wall(*pos, direction) and not maze.is_solid(*pos):
            nx, ny = pos[0] + delta[0], pos[1] + delta[1]
            if blocked is not None and (nx, ny) in blocked:
                continue
            possible.append((nx, ny))
    return tuple(possible)
