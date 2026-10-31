from .config import Config

class Engine:
    def __init__(self, config: Config) -> None:
        self.__config: Config = config

    def run(self) -> None:
        # Run the game pipeline
        # Create all entity components
        # Create visual
        # run Game loop
        # === Per Level ===
        ...
