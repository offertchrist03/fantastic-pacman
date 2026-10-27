from enum import IntFlag


class Direction(IntFlag):
    NORTH = 0b0001
    EAST = 0b0010
    SOUTH = 0b0100
    WEST = 0b1000


class DirectionUtils:
    ALL = (
        Direction.NORTH
        | Direction.EAST
        | Direction.SOUTH
        | Direction.WEST
    )

    DELTAS: dict[Direction, tuple[int, int]] = {
        Direction.NORTH: (0, 1),
        Direction.EAST: (1, 0),
        Direction.SOUTH: (0, -1),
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
        return (
            cell >= 0 and
            (cell & ~int(DirectionUtils.ALL) == 0)
        )
