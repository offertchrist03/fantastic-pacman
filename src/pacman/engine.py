from .config import Config
from .cli import Reporter

class Engine:
    def __init__(self) -> None:
        self.__reporter: Reporter = Reporter("Engine")

    def run(self, config: Config) -> None:
        # Run the game pipeline
        # Create all entity components
        # Create visual
        # run Game loop
        # === Per Level ===
        ...
