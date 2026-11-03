
import sys
import termios
import tty

from pacman.maze import Maze, Direction
from pacman.entities.entity import Entity, Position


class Pacman(Entity):
    def __init__(
        self,
        start_position: Position,
        maze: Maze,
    ) -> None:
        super().__init__(start_position, maze, "Pacman")
        self._maze = maze

    def update(self) -> None:
        key = self.__get_input()

        if key == "q":
            return

        directions = {
            "w": (0, -1, Direction.NORTH),
            "d": (1, 0, Direction.EAST),
            "s": (0, 1, Direction.SOUTH),
            "a": (-1, 0, Direction.WEST),
        }

        movement = directions.get(key)

        if movement is None:
            return

        dx, dy, direction = movement

        x, y = self.position
        nx, ny = x + dx, y + dy

        # Check maze boundaries
        if not self._maze.in_bounds(nx, ny):
            return

        # Check walls
        if self._maze.has_wall(x, y, direction):
            return

        self._position = (nx, ny)

    def __get_input(self) -> str:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)

        try:
            tty.setcbreak(fd)
            return sys.stdin.read(1).lower()
        finally:
            termios.tcsetattr(
                fd,
                termios.TCSADRAIN,
                old_settings,
            )
