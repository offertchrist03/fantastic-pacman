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
from .utils import PACMAN_ASCII_RAW


class Pacman:
    """Core of the program."""

    def __init__(self) -> None:
        """Create the reporter, config loader and logger.

        Nothing is loaded yet: the banner is printed and the config is
        read when ``run`` is called.
        """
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
        """Validate the command line and load the configuration.

        If the argument is invalid, the error is reported and logged,
        and the game falls back to its default configuration. The error
        log path is then taken from the loaded configuration, and the
        configuration actually used is written to its log file.
        """
        self.__reporter.info("Setup Environment")

        path: Path | None = None
        try:
            path = validate_argument()
        except ArgumentError as e:
            self.__reporter.error(e)
            self.__reporter.info(application_usage())
            self.__logger.exception(e, self.__error_path)
            self.__reporter.warning(
                "Fall back to game predefine configuration"
            )

        self.__config = self.__loader.load(path)
        self.__error_path = self.__config.storage.error_path
        self.__logger.config_log(
            self.__config,
            self.__config.storage.used_config
        )

    def __run_render(self, pacman_play: PacmanPlay) -> None:
        """Run the application starting on the main menu.

        Builds the renderer with the configured highscore file, then
        switches between the menu and the game until the window is
        closed. Pygame is shut down on the way out. Does nothing when
        no configuration is loaded.

        Args:
            pacman_play: Game logic object the renderer drives.
        """
        if not self.__config:
            return None
        file = self.__config.storage.highscore_filename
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
