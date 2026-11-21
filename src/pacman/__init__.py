"""Public API of the pacman routing package.

Exports:
    Pacman: Core class that sets up and runs the game.
    pac_run: Function that builds a ``Pacman`` and runs it.
"""

from .core import Pacman
from .__main__ import pac_run

__all__: list[str] = ["Pacman", "pac_run"]
