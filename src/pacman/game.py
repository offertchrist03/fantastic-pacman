from pacman.maze import MazeFactory, Maze
from enum import Enum, auto
from pacman.config import LevelConfig
from pacman.cli import Reporter
from pacman.config import Config

class PlayState(Enum):
    PAUSE = auto()
    RUN = auto()
    CHEATED = auto()
    WIN = auto()
    LOSE = auto()


class GameLevel:
    """Generate the maze and list of Item
    """
    def __init__(self, level: LevelConfig) -> None:
        pass


class PacmanPlay:
    def __init__(self, config: Config) -> None:
        self.config: Config = config
        self.reporter: Reporter = Reporter("Game")

        self.level: int = 1
        self.score: int = 0
        self.state: PlayState = PlayState.PAUSE

        self.time: int = 0
        self.lvl_len: int = 0
        self.current_life: int = 0

        self.__setup()
        self.play()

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
        self.state = PlayState.RUN

    def up_score(self, score: int) -> None:
        self.score += score

    def up_level(self) -> bool:
        self.level += 1
        self.reporter.info("LEVEL UP")
        if self.level >= self.lvl_len:
            self.state = PlayState.WIN
            print("=== You win ===")
            return False
        self.report_level()
        return True

    def decrease_health(self) -> None:
        self.current_life -= 1
        if self.current_life <= 0:
            self.state = PlayState.LOSE

    def get_game_level(self) -> LevelConfig:
        return self.config.levels[self.level - 1]

    def play(self) -> None:
        maze_factory: MazeFactory = MazeFactory()

        current_level: LevelConfig = self.get_game_level()
        maze: Maze = maze_factory.generate(current_level)
        print(maze.grid)
        # with open(self.config.maze_output, "w") as file:
        #     file.write(maze)
