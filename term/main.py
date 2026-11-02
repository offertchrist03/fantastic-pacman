from pacman.setup import ConfigLoader
from pacman.cli import validate_argument
from pacman.config import *
from pacman.maze import Maze, MazeFactory, MazeGrid
from pacman.entities.ghost.pathfinder import Pathfinder
from pacman.entities.ghost.pathfinder.astar import AStar
from pacman.entities.ghost.pathfinder.bfs import BFS
import time
from render import render_maze


def main() -> None:
    try:
        p = validate_argument()
        loader: ConfigLoader = ConfigLoader()
        config: Config = loader.load(p)
        maze_factory: MazeFactory = MazeFactory()

        use_level: LevelConfig = config.levels[0]
        maze: Maze = maze_factory.generate(use_level)
        pathfinder: Pathfinder = AStar()
        last = (len(maze.grid[0]) - 1, len(maze.grid) - 1)
        path: list[tuple[int, int]] = pathfinder.find_path(
            maze, (0, 0), last
        )
        render_maze(maze.grid, path)

    except Exception as e:
        print(type(e).__name__, e)


if __name__ == "__main__":
    main()
