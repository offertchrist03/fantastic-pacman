"""Call point for the Pac-Man application.

Launches the render facade (main menu -> game). Used by ``make run``.
Works with ``python3 pac-man.py config.json`` without PYTHONPATH.
"""

from pacman import pac_run
import sys


if __name__ == "__main__":
    pac_run()
    sys.exit(0)
