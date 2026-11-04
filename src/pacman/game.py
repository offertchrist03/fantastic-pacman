import time
from pacman.cli import Reporter
from pacman.config import Config


class PacmanPlay:
    def __init__(self, config: Config) -> None:
        self.config: Config = config
        self.reporter: Reporter = Reporter("Game")

        self.level: int = 1
        self.score: int = 0
        self.finished: int = False

        self.time: int = 0
        self.lvl_len: int = 0
        self.current_life: int = 0

        self.__setup()

    def report_level(self) -> None:
        self.reporter.info(
            (f"Level: {self.level} - Lives: {self.current_life}"
            f" - Score: {self.score}")
        )

    def __setup(self) -> None:
        self.current_life = self.config.game.lives
        self.time = self.config.game.level_max_time
        self.lvl_len = len(self.config.levels)
        self.reporter.info("Game setup loaded")
        self.report_level()

    def up_score(self, score: int) -> None:
        self.score += score

    def up_level(self) -> bool:
        self.level += 1
        self.reporter.info("LEVEL UP")
        if self.level >= self.lvl_len:
            self.finished = True
            print("=== You win ===")
            return False
        self.report_level()
        return True

    def get_level(self) -> None:
        pass
