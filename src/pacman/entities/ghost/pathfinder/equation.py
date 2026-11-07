from ...entity import Position
from ....maze import Maze


def clamp_target_to_bounds(
    pos: Position, target: Position,
    maze: Maze
) -> Position:
    if target[0] >= 0:
        x = min(target[0], maze.width - 1)
    else:
        x = 0
    if target[1] >= 0:
        y = min(target[1], maze.height - 1)
    else:
        y = 0
    return x, y
