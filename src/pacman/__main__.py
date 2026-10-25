"""Entry point for the Fantastic Pac-Man package.

Launches the render facade on the main menu. Further pages (game,
instructions, etc.) will be wired once the core logic is available.
"""

from __future__ import annotations

import sys

from pacman.render import Page, Renderer


def main() -> None:
    """Run the application starting on the main menu."""

    scores = [
                ("TRAKOTOZ", 850),
                ("MAHENDRI", 840),
                ("JOHN", 700),
                ("DOE", 620),
                ("ALICE", 560),
                ("CLARA", 560),
                ("BRUCE", 400),
                ("WAYNE", 300),
                ("CLARK", 280),
                ("KENT", 150),
            ]

    renderer = Renderer(scores)
    try:
        next_page = renderer.run_menu_loop()
        # Placeholder: other pages will be handled by the future core loop.
        if next_page is Page.GAME:
            print("GAME page requested – core not yet connected.")
        elif next_page is Page.INSTRUCTIONS:
            print("INSTRUCTIONS page requested – not yet implemented.")
        elif next_page is Page.README:
            print("README page requested – not yet implemented.")
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        renderer.quit()
        print("=== Program Stopped ===")


if __name__ == "__main__":
    main()
    sys.exit(0)
