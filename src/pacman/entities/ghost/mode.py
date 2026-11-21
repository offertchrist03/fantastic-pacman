"""Ghost states and a helper that looks up walkable neighbour cells."""

from enum import Enum, auto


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
