"""Call point for the Pac-Man application.

Launches the render facade (main menu -> game). Used by ``make run``.
Works with ``python3 pac-man.py config.json`` without PYTHONPATH.
"""

from pacman import pac_run

import sys
from pathlib import Path

# The package lives in ./src (src layout). Put it on sys.path relative to this
# file, so the script works from any working directory and without PYTHONPATH.
SRC_DIR: Path = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

if __name__ == "__main__":
    pac_run()
    sys.exit(0)
