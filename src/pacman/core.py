"""Top-level orchestration of setup."""

from .setup import Reporter, ConfigLoader
from .utils import Syntax, PacmanError
import time


class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Print the introduction banner and initialize the core reporter."""
        self.__reporter: Reporter = Reporter("Core")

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
            time.sleep(0.02)

    def __setup(self) -> None:
        self.__reporter.info("Setup Environment")
        self.__config: ConfigLoader = ConfigLoader()

    def run(self) -> None:
        """Run the full program.

        Catches and logs any PacmanError raised
        during setup or execution.
        """
        try:
            self.__introduction()
            self.__setup()
            data = self.__config.get_game_config()

            if data is None:
                return

            print("Game Config:", data.game_config)
            print()
            print("Scoring:", data.scoring)
            print()
            print("Storage:", data.scoring)
            print()

            for level in data.levels:
                print(level)

        except PacmanError as e:
            self.__reporter.error(e)

        except (KeyboardInterrupt, EOFError):
            return

        except Exception as e:
            print("Unexpected Error:", e)

        finally:
            self.__reporter.info("=== Pacman Finished ===")
