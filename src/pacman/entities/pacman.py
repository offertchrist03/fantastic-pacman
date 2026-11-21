"""Pac-Man entity: grid movement driven by the player's input.

Pac-Man lives on the maze grid: his position is always a whole cell and
``update()`` advances him by AT MOST one cell. WHEN ``update()`` is called
(the speed) is decided by the game loop, not here. The entity only knows
the movement RULES:

1. The player's last key press is remembered (``_desired``).
2. At each step, if the wanted direction is free, Pac-Man turns to it.
   If it is blocked by a wall, the request is kept ("cornering": press
   early, he turns at the first opening).
3. Then he moves one cell along his heading, or stays put if a wall is
   in front of him.
"""

from ..maze import Maze, Direction
from .entity import Entity, EntityDirection, Position


# Sprite facing -> wall bit of the CURRENT cell that blocks that way.
_WALL: dict[EntityDirection, Direction] = {
    EntityDirection.UP: Direction.NORTH,
    EntityDirection.RIGHT: Direction.EAST,
    EntityDirection.DOWN: Direction.SOUTH,
    EntityDirection.LEFT: Direction.WEST,
}

# Sprite facing -> (dx, dy). y grows downward, like the grid rows.
_DELTA: dict[EntityDirection, Position] = {
    EntityDirection.UP: (0, -1),
    EntityDirection.RIGHT: (1, 0),
    EntityDirection.DOWN: (0, 1),
    EntityDirection.LEFT: (-1, 0),
}


class Pacman(Entity):
    """The player: moves one cell per step along the requested heading."""

    def __init__(
        self,
        start_position: Position,
        maze: Maze,
        name: str = "Pacman",
        sprite_name: str = "pacman",
    ) -> None:
        """Place Pac-Man on his spawn cell, facing right.

        Args:
            start_position: Spawn cell, also used by ``reset()``.
            maze: Maze he moves in.
            name: Name of the entity.
            sprite_name: Name of the sprite to draw.
        """
        super().__init__(
            start_position,
            maze,
            name,
            sprite_name,
            EntityDirection.RIGHT
        )
        self._spawn: Position = start_position
        # Direction he is really travelling (None until the first key).
        self._heading: EntityDirection | None = None
        # Direction the player asked for (buffered until it is possible).
        self._desired: EntityDirection | None = None
        # True if the last update() actually changed his cell.
        self._moving: bool = False

    @property
    def spawn(self) -> Position:
        """Cell Pac-Man starts on and returns to after losing a life."""
        return self._spawn

    @property
    def moving(self) -> bool:
        """True if the last ``update()`` moved him to a new cell."""
        return self._moving

    def set_desired_direction(self, direction: EntityDirection) -> None:
        """Remember where the player wants to go (called on key press).

        Args:
            direction: Wanted direction. It is applied by the next
                ``update()`` where the way is free.
        """
        self._desired = direction

    def reset(self) -> None:
        """Back to the spawn cell, motionless (after losing a life)."""
        self._position = self._spawn
        self._previous_position = None
        self._heading = None
        self._desired = None
        self._moving = False
        self._entity_direction = EntityDirection.RIGHT

    def _can_move(self, direction: EntityDirection) -> bool:
        """Is the neighbouring cell in ``direction`` reachable?.

        Only the wall bit of the current cell is checked: walls are
        symmetric (validate_playable guarantees it), and the border
        cells have their outer walls closed. The bounds test is a cheap
        safety net.

        Args:
            direction: Direction to test from the current cell.

        Returns:
            True if the neighbour is inside the maze and not walled off.
        """
        x, y = self._position
        dx, dy = _DELTA[direction]
        return (
            self._maze.in_bounds(x + dx, y + dy)
            and not self._maze.has_wall(x, y, _WALL[direction])
        )

    def update(self) -> None:
        """Advance one step: try to turn, then try to move.

        The wanted direction becomes the heading as soon as it is free,
        then he moves one cell along the heading unless a wall is in
        front of him. ``moving`` tells whether a move happened.
        """
        self._moving = False

        # 1) Turn if the player's request is possible right now.
        #    Reversing (LEFT while going RIGHT) is allowed anywhere:
        #    it is simply "free" like any other direction.
        if self._desired is not None and self._can_move(self._desired):
            self._heading = self._desired
            # The sprite only changes facing when the turn really
            # happens, not when the key is pressed.
            self._entity_direction = self._desired

        # 2) Move forward, or stay if there is no heading / a wall ahead.
        if self._heading is None or not self._can_move(self._heading):
            return

        dx, dy = _DELTA[self._heading]
        # `previous` feeds Entity.direction, which Pinky uses to aim
        # ahead of Pac-Man. It is only updated when we really move.
        self._previous_position = self._position
        self._position = (self._position[0] + dx, self._position[1] + dy)
        self._moving = True
