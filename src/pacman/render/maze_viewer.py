"""this module is used by game_screen, This will show on the grid:
- Take the position of the pacman, the direction of the pacman
- Take the position of all ghost, the direction of all ghost
- Draws the maze walls and items from a hexadecimal tile grid.

"""

from pacman.render.view_model import Item
from pacman.entities.entity import Entity


class MazeViewer:
    def __init__(
        self,
        maze: list[list[int]],
        pacman: Entity,
        ghosts: list[Entity],
        pacgums: list[Item]
    ) -> None:
        pass
