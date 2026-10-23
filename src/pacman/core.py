"""Top-level orchestration of setup."""

from .models import Config
from .setup import Reporter, ConfigLoader, Logger
from .utils import Syntax, PacmanError
import time
from pathlib import Path


class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Print the introduction banner and initialize the core reporter."""
        self.__reporter: Reporter = Reporter("Core")
        self.__loader: ConfigLoader = ConfigLoader()
        self.__logger: Logger = Logger()
        self.__error_path: Path = Path("./log/traceback.log")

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

    def __setup(self) -> bool:
        self.__reporter.info("Setup Environment")
        self.__config: Config | None = self.__loader.get_game_config()

        if self.__config is None:
            return False

        self.__error_path = self.__config.storage.error_path
        self.__logger.config_log(
            self.__config,
            self.__config.storage.used_config
        )
        return True

    def run(self) -> None:
        """Run the full program.

        Catches and logs any PacmanError raised
        during setup or execution.
        """
        try:
            self.__introduction()
            if not self.__setup():
                return

        except PacmanError as e:
            self.__reporter.error(e)

        except (KeyboardInterrupt, EOFError):
            return

        except Exception as e:
            self.__reporter.error(e)
            self.__logger.exception(e, self.__error_path)

        finally:
            self.__reporter.info("=== Pacman Finished ===")


def pac_run() -> None:
    """Run the Pac-Man application.

    Have fun😁!
    """
    program: Pacman = Pacman()
    program.run()
