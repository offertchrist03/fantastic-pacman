"""Top-level orchestration of setup."""

from .cli import Reporter
from .utils import Syntax, PacmanError
import time


class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Print the introduction banner and initialize the core reporter."""
        self.__reporter: Reporter = Reporter("Pacman")
        self.__introduction()

    def __introduction(self) -> None:
        """Print the application's ASCII-art banner."""
        raw: list[str] = [
            r"  /$$$$$$  /$$                             /$$",
            r" /$$__  $$| $$                            | $$",
            r"| $$  \__/| $$$$$$$   /$$$$$$   /$$$$$$$ /$$$$$$   /$$$$$$$",
            r"| $$ /$$$$| $$__  $$ /$$__  $$ /$$_____/|_  $$_/  /$$_____/",
            r"| $$|_  $$| $$  \ $$| $$  \ $$|  $$$$$$   | $$   |  $$$$$$ ",
            r"| $$  \ $$| $$  | $$| $$  | $$ \____  $$  | $$ /$$\____  $$",
            r"|  $$$$$$/| $$  | $$|  $$$$$$/ /$$$$$$$/  |  $$$$//$$$$$$$/",
            r" \______/ |__/  |__/ \______/ |_______/    \___/ |_______/ "
        ]
        print(Syntax.CLEAR)
        for r in raw:
            print(Syntax.ITALIC, Syntax.CYAN, r, Syntax.RESET)
            time.sleep(0.05)

    def __setup(self) -> None:
        self.__reporter.info("Setup Environment")

    def run(self) -> None:
        """Run the full program.

        Catches and logs any PacmanError raised
        during setup or execution.
        """
        try:
            self.__setup()

        except PacmanError as e:
            self.__reporter.error(f"Error: {e}")

        self.__reporter.info("=== Pacman Finished ===")
