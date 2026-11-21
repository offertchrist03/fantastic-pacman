"""Entities package: Pac-Man, the ghosts and the factory that builds them.

Public API:
    create_entities: Builds Pac-Man and the four ghosts for a maze.
    Pacman: The player entity.
    Ghost: Base class of the ghosts.
    Blinky: Ghost that chases Pac-Man.
    Pinky: Ghost that aims ahead of Pac-Man.
    Clyde: One of the four ghosts.
"""

from .factory import create_entities
from .pacman import Pacman
from .ghost import Ghost, Blinky, Pinky, Clyde


__all__: list[str] = [
    "create_entities",
    "Pacman",
    "Ghost",
    "Blinky",
    "Pinky",
    "Clyde"
]
