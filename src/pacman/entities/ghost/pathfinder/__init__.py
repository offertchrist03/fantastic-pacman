"""Pathfinding package used by the ghosts.

Public API:
    Pathfinder: Abstract interface of a pathfinding algorithm.
    AStar: A* search.
    BFS: Breadth-first search.
    clamp_target_to_bounds: Brings a target back inside the maze.
    euclidean_dist: Straight-line distance between two cells.
    find_patrol_path: Lists the walkable cells next to a cell.
"""

from .pathfinder import Pathfinder
from .astar import AStar
from .bfs import BFS
from .equation import clamp_target_to_bounds, euclidean_dist, find_patrol_path


__all__: list[str] = [
    "Pathfinder",
    "AStar",
    "BFS",
    "clamp_target_to_bounds",
    "euclidean_dist",
    "find_patrol_path"
]
