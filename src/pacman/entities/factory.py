from .entity import Entity
from .ghost import Blinky, Pinky
from .ghost.pathfinder import Pathfinder, AStar
from .pacman import Pacman
from ..maze import Maze
from the_pacman import Pacman


def create_entities(
    maze: Maze,
    pathfinder: Pathfinder = AStar()
) -> tuple[Entity, ...]:
    pacman: Pacman = Pacman(
        ((len(maze.grid[0]) // 2) - 1, (len(maze.grid) // 2) - 1),
        maze
    )
    blinky: Blinky = Blinky(
        (0, 0),
        maze,
        "Blinky",
        pathfinder,
        pacman
    )
    pinky: Pinky = Pinky(
        (len(maze.grid[0]) - 1, len(maze.grid) - 1),
        maze,
        "Blinky",
        pathfinder,
        pacman
    )
    return (pacman, blinky, pinky)
