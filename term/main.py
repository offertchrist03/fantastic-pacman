from pacman.setup import ConfigLoader
from pacman.cli import validate_argument
from pacman.config import *
from pacman.maze import Maze, MazeFactory, MazeGrid
from pacman.entities.ghost.pathfinder import Pathfinder
from pacman.entities.ghost.pathfinder.astar import AStar
from pacman.entities.ghost.pathfinder.bfs import BFS
from pacman.utils.error import ArgumentError
from pacman.cli.argument import application_usage
from pacman.entities.ghost.blinky import Blinky
from pacman.entities.ghost.pinky import Pinky
from .the_pacman import Pacman

import time
from .render import render_maze
import time


def simulate(
    maze: Maze,
    blinky: Blinky,
    pinky: Pinky,
    pacman: Pacman,
    interval: float = 0.1,
) -> None:

    while True:
        print("\033[2J\033[H", end="")

        render_maze(maze, blinky, pinky, pacman)

        pacman.update()
        blinky.update()
        pinky.update()

        if blinky.position == pacman.position:
            msg = "Blinky caught Pacman!"
            break

        if pinky.position == pacman.position:
            msg = "Pinky caught Pacman!"
            break


        # print(f"Pacman position: {pacman.position}")
        # print(f"Blinky position: {blinky.position}")
        time.sleep(interval)

    print("\033[2J\033[H", end="")
    render_maze(maze, blinky, pacman)
    print(msg)


def main() -> None:
    try:
        p = validate_argument()
        loader: ConfigLoader = ConfigLoader()
        config: Config = loader.load(p)
        maze_factory: MazeFactory = MazeFactory()

        use_level: LevelConfig = config.levels[3]
        maze: Maze = maze_factory.generate(use_level)

        pacman: Pacman = Pacman(
            ((len(maze.grid[0]) // 2) - 1, (len(maze.grid) // 2) - 1),
            maze
        )
        blinky: Blinky = Blinky(
            (0, 0),
            maze,
            "Blinky",
            AStar(),
            pacman
        )
        pinky: Pinky = Pinky(
            (len(maze.grid[0]) - 1, len(maze.grid) - 1),
            maze,
            "Pinky",
            AStar(),
            pacman
        )
        simulate(maze, blinky, pinky, pacman)

    except ArgumentError as e:
        a = application_usage()
        print(type(e).__name__, e, a)


if __name__ == "__main__":
    main()
