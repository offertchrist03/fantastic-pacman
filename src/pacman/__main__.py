"""Entry point for the Fantastic Pac-Man package.

Launches the render facade on the main menu. Instructions and README
pages are handled inside the menu loop. The GAME page is reported until
the core logic is connected.
"""

from __future__ import annotations

import sys

from pacman.render import Page, Renderer


def main() -> None:
    """Run the application starting on the main menu."""
    renderer = Renderer()
    try:
        next_page = renderer.run_menu_loop()
        if next_page is Page.GAME and renderer.running:
            print("GAME page requested – core not yet connected.")
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        renderer.quit()
        print("=== Program Stopped ===")


if __name__ == "__main__":
    main()
    sys.exit(0)
