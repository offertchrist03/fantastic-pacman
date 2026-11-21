"""Ghost package: the ghost base class, the four ghosts and the scheduler.

Public API:
    Ghost: Abstract base class of every ghost.
    Blinky: Ghost that chases Pac-Man directly.
    Pinky: Ghost that aims ahead of Pac-Man.
    Clyde: Ghost that backs off when close to Pac-Man.
    Inky: Ghost that aims using Blinky's position.
    GhostScheduler: Clock that switches ghosts between scatter and chase.
"""

from .base import Ghost
from .mode import GhostState
from .scheduler import GhostScheduler
from .blinky import Blinky
from .pinky import Pinky
from .clyde import Clyde
from .inky import Inky


__all__: list[str] = [
    "Ghost",
    "GhostState",
    "Blinky",
    "Pinky",
    "Clyde",
    "Inky",
    "GhostScheduler"
]
