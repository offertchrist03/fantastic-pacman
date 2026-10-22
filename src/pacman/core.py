"""Top-level orchestration of setup."""

from .models import Config
from .setup import Reporter, ConfigLoader, Logger
from .utils import Syntax, PacmanError
import time


class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Print the introduction banner and initialize the core reporter."""
        self.__reporter: Reporter = Reporter("Core")
        self.__config: ConfigLoader = ConfigLoader()
        self.__logger: Logger = Logger()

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
        self.__configuration: Config | None = self.__config.get_game_config()

        if self.__configuration is None:
            return False

        self.__logger.config_log(
            self.__configuration,
            self.__configuration.storage.used_config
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
            print("Unexpected Error:", e)

        finally:
            self.__reporter.info("=== Pacman Finished ===")
