"""Wall directions of a maze cell and a few helpers around them."""

from enum import IntFlag


class Direction(IntFlag):
    """Wall bit flags of one maze cell.

    A set bit means there is a wall on that side of the cell.

    Attributes:
        NORTH: Wall on the north side.
        EAST: Wall on the east side.
        SOUTH: Wall on the south side.
        WEST: Wall on the west side.
    """

    NORTH = 0b0001
    EAST = 0b0010
    SOUTH = 0b0100
    WEST = 0b1000


class DirectionUtils:
    """Constants and helpers for working with ``Direction`` values.

    Attributes:
        ALL: Mask with all four direction bits set (a fully walled cell).
        DELTAS: ``(dx, dy)`` step for each direction. The y axis grows
            downward, so NORTH is ``(0, -1)``.
        OPPOSITE: The direction facing the opposite way.
    """

    ALL = (
        Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST
    )

    DELTAS: dict[Direction, tuple[int, int]] = {
        Direction.NORTH: (0, -1),
        Direction.EAST: (1, 0),
        Direction.SOUTH: (0, 1),
        Direction.WEST: (-1, 0)
    }

    OPPOSITE: dict[Direction, Direction] = {
        Direction.NORTH: Direction.SOUTH,
        Direction.EAST: Direction.WEST,
        Direction.SOUTH: Direction.NORTH,
        Direction.WEST: Direction.EAST
    }

    @staticmethod
    def is_valid_mask(cell: int) -> bool:
        """Check that a cell value only uses the four wall bits.

        Args:
            cell: Raw cell value from a maze grid.

        Returns:
            True if the value is not negative and has no bit set
            outside ``ALL``, otherwise False.
        """
        return (
            cell >= 0 and (cell & ~int(DirectionUtils.ALL) == 0)
        )
