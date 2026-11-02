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
from pacman.entities.pacman import Pacman

import time
from render import render_maze
import time


def simulate(
    maze: Maze,
    blinky: Blinky,
    pacman: Pacman,
    interval: float = 0.1,
) -> None:

    while blinky.position != pacman.position:
        print("\033[2J\033[H", end="")

        render_maze(maze.grid, blinky, pacman)

        blinky.update()
        pacman.update()

        print(f"Pacman position: {pacman.position}")
        # print(f"Blinky position: {blinky.position}")
        time.sleep(interval)

    print("\033[2J\033[H", end="")
    render_maze(maze.grid, blinky, pacman)
    print("Blinky caught Pacman!")


def main() -> None:
    try:
        p = validate_argument()
        loader: ConfigLoader = ConfigLoader()
        config: Config = loader.load(p)
        maze_factory: MazeFactory = MazeFactory()

        use_level: LevelConfig = config.levels[3]
        maze: Maze = maze_factory.generate(use_level)

        pacman: Pacman = Pacman(
            (len(maze.grid[0])//2, len(maze.grid)//2),
            maze
        )
        blinky: Blinky = Blinky(
            (len(maze.grid[0]) - 1, len(maze.grid) - 1),
            maze,
            [pacman],
            AStar()
        )
        simulate(maze, blinky, pacman)

    except ArgumentError as e:
        a = application_usage()
        print(type(e).__name__, e, a)



if __name__ == "__main__":
    main()
