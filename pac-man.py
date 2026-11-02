"""Call point for the Pac-Man application.

Launches the render facade (main menu -> game). Used by ``make run``.
Works with ``python3 pac-man.py config.json`` without PYTHONPATH.
"""

from __future__ import annotations

import sys
from pathlib import Path

# The package lives in ./src (src layout). Put it on sys.path relative to this
# file, so the script works from any working directory and without PYTHONPATH.
SRC_DIR: Path = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from pacman.__main__ import main  # noqa: E402  (import after sys.path edit)


if __name__ == "__main__":
    try:
        main()
    except Exception as err:
        # Clean message on stderr and a non-zero exit code, so `make`
        # reports the failure instead of pretending it succeeded.
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)
