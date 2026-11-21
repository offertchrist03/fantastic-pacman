"""Geometry helpers for ghost targets: clamping, distance and patrol."""

import math
from ...entity import Position
from ....maze import Maze, DirectionUtils


def clamp_target_to_bounds(
    pos: Position, target: Position,
    maze: Maze
) -> Position:
    """Bring a target back inside the maze, along the line from ``pos``.

    A target already inside the maze is returned unchanged. Otherwise
    the line from ``pos`` to ``target`` is cut where it crosses the
    border, and the crossing is clamped to the maze.

    A vertical line is clamped directly to the bottom row (a target
    above the top row is returned with its own, negative y). For a
    target past the right border, the code returns
    ``(clamped_y, height - 1)``, which does not follow the rule above.

    Args:
        pos: Cell the line starts from (inside the maze).
        target: Wanted target, possibly outside the maze.
        maze: Maze whose size gives the bounds.

    Returns:
        The clamped target.
    """
    if 0 <= target[0] < maze.width and 0 <= target[1] < maze.height:
        return target

    if target[0] == pos[0]:
        y = maze.height - 1 if target[1] >= maze.height else target[1]
        return pos[0], y

    m = (target[1] - pos[1]) / (target[0] - pos[0])
    b = pos[1] - (m * pos[0])

    if target[1] < 0:
        intersect = -b / m
        x = int(max(0, min(intersect, maze.width - 1)))
        return x, 0
    elif target[1] >= maze.height:
        intersect = ((maze.height - 1) - b) / m
        x = int(max(0, min(intersect, maze.width - 1)))
        return x, maze.height - 1

    if target[0] < 0:
        intersect = b
        y = int(max(0, min(intersect, maze.height - 1)))
        return 0, y
    elif target[0] >= maze.width:
        intersect = (m * (maze.width - 1)) + b
        x = int(max(0, min(intersect, maze.height - 1)))
        return x, maze.height - 1

    return target


def euclidean_dist(pos1: Position, pos2: Position) -> float:
    """Compute the straight-line distance between two cells.

    Args:
        pos1: First cell.
        pos2: Second cell.

    Returns:
        The Euclidean distance.
    """
    return math.sqrt(
        ((pos2[0] - pos1[0]) ** 2)
        + ((pos2[1] - pos1[1]) ** 2)
    )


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
