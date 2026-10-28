"""Entry point for the Fantastic Pac-Man package.

Launches the render facade on the main menu. Instructions and README
pages are handled inside the menu loop. When GAME is requested the
gameplay page (HUD + maze frame) is shown until the user presses ESC.
"""

from __future__ import annotations

import sys

from pacman.render import Page, Renderer


def main() -> None:
    """Run the application starting on the main menu."""
    renderer = Renderer()
    try:
        while renderer.running:
            next_page = renderer.run_menu_loop()
            if not renderer.running:
                break
            if next_page is Page.GAME:
                # Demo view until core supplies a real GameView.
                renderer.run_game_loop()
            else:
                break
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        renderer.quit()
        print("=== Program Stopped ===")

from .core import pac_run

if __name__ == "__main__":
    main()
    sys.exit(0)
