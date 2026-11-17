from mazegenerator import MazeGenerator


def test_maze_creation() -> None:
    maze_gen = MazeGenerator((20, 20))

    # Get the maze structure
    maze_grid = maze_gen.maze
    shortest_path = maze_gen.shortest_path

    assert len(maze_grid[0]) == 20
    assert len(maze_grid) == 20
    assert maze_gen.maze_entry == (0, 0)
    assert maze_gen.maze_exit == (19, 19)
