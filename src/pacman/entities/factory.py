"""Builds Pac-Man and the four ghosts for a maze."""

from .entity import nearest_open_cell
from .pacman import Pacman
from .ghost import Ghost, Blinky, Pinky, Clyde, Inky, GhostScheduler
from .ghost.pathfinder import Pathfinder, AStar
from ..maze import Maze


def create_entities(
    maze: Maze,
    pathfinder: Pathfinder | None = None
) -> tuple[Pacman, tuple[Ghost, ...], GhostScheduler]:
    """Create Pac-Man and the ghosts for ``maze``.

    Every spawn goes through ``nearest_open_cell``: the centre of the
    maze is usually the solid "42" block, and a pathfinder refuses to
    start from (or go to) a solid cell.

    Pac-Man spawns near the centre; Blinky, Inky, Clyde and Pinky spawn
    near the top-left, top-right, bottom-left and bottom-right corners.

    Args:
        maze: Maze the entities will live in.
        pathfinder: Pathfinder shared by all ghosts. Defaults to
            ``AStar``.

    Returns:
        ``(pacman, ghosts)``. The ghosts keep a reference to Pac-Man
        because they hunt him.
    """
    finder: Pathfinder = pathfinder if pathfinder is not None else AStar()
    width, height = maze.width, maze.height

    pacman: Pacman = Pacman(
        nearest_open_cell(maze, (width // 2, height // 2)),
        maze
    )
    scheduler: GhostScheduler = GhostScheduler()
    blinky: Blinky = Blinky(
        nearest_open_cell(maze, (0, 0)),
        maze,
        "Blinky",
        finder,
        scheduler,
        pacman,
        sprite_name="blinky"
    )
    pinky: Pinky = Pinky(
        nearest_open_cell(maze, (width - 1, height - 1)),
        maze,
        "Pinky",
        finder,
        scheduler,
        pacman,
        sprite_name="pinky"
    )
    inky: Inky = Inky(
        nearest_open_cell(maze, (width - 1, 0)),
        maze,
        "Inky",
        finder,
        scheduler,
        pacman,
        blinky,
        sprite_name="inky"
    )
    clyde: Clyde = Clyde(
        nearest_open_cell(maze, (0, height - 1)),
        maze,
        "Clyde",
        finder,
        scheduler,
        pacman,
        sprite_name="clyde"
    )
    return pacman, (blinky, pinky, inky, clyde), scheduler
