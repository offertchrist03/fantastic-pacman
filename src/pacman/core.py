"""Top-level orchestration of setup."""

from pacman.render import RenderConfig
import time
from pathlib import Path
from .game import PacmanPlay
from .config import Config
from .setup import ConfigLoader, Logger
from .utils import Syntax, PacmanError, ArgumentError
from .cli import validate_argument, application_usage, Reporter
from .render import Page, Renderer
from .utils import PACMAN_ASCII_RAW, DEFAULT_CONFIG



class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Print the introduction banner and initialize the core reporter."""
        self.__reporter: Reporter = Reporter("Core")
        self.__loader: ConfigLoader = ConfigLoader()
        self.__logger: Logger = Logger()
        self.__error_path: Path = Path("./log/traceback.log")
        self.__config: Config | None = None

        self.__pacman_play: PacmanPlay | None = None

    def __introduction(self) -> None:
        """Print the application's ASCII-art banner."""
        raw: list[str] = PACMAN_ASCII_RAW
        print(Syntax.CLEAR)
        for r in raw:
            print(Syntax.ITALIC, Syntax.CYAN, r, Syntax.RESET)
            time.sleep(0.02)

    def __setup(self) -> None:
        self.__reporter.info("Setup Environment")
        try:
            path: Path = validate_argument()
            self.__config = self.__loader.load(path)

        except ArgumentError as e:
            self.__reporter.error(e)
            self.__reporter.warning("Back to default game configuration")
            self.__config = self.__loader.load_raw(DEFAULT_CONFIG)

        self.__error_path = self.__config.storage.error_path
        self.__logger.config_log(
            self.__config,
            self.__config.storage.used_config
        )

    def __run_render(self, pacman_play: PacmanPlay) -> None:
        """Run the application starting on the main menu."""
        if not self.__config:
            return None
        file = self.__config.storage.highscore_filename
        print("PAAATHHHHH", file)
        print("PAAATHHHHH", self.__config.storage.error_path)
        render_cfg = RenderConfig(
            highscore_file=file
        )
        renderer = Renderer(
            pacman_play=pacman_play,
            render_cfg=render_cfg
        )
        try:
            while renderer.running:
                next_page = renderer.run_menu_loop()
                if not renderer.running:
                    break
                if next_page is Page.GAME:
                    _ = renderer.run_game_loop()
                else:
                    break
        except (KeyboardInterrupt, SystemExit):
            pass
        finally:
            renderer.quit()

    def run(self) -> None:
        """Run the full program.

        Catches and logs any PacmanError raised
        during setup or execution.
        """
        try:
            self.__introduction()
            self.__setup()

            if not self.__config:
                raise PacmanError("Error or missing configuration")

            self.__pacman_play = PacmanPlay(
                self.__config
            )
            self.__run_render(self.__pacman_play)


        except ArgumentError as e:
            self.__reporter.error(e)
            self.__reporter.info(application_usage())
            self.__logger.exception(e, self.__error_path)

        except PacmanError as e:
            self.__reporter.error(e)
            self.__logger.exception(e, self.__error_path)

        except (KeyboardInterrupt, EOFError):
            return

        except Exception as e:
            self.__reporter.error(e)
            self.__logger.exception(e, self.__error_path)

        finally:
            self.__reporter.info("=== Pacman Closed ===")
