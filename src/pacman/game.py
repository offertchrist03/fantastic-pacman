"""Game orchestration: levels, score, lives and maze/item generation."""

from __future__ import annotations

import random
from enum import Enum, auto

from pacman.cli import Reporter
from pacman.config import Config, LevelConfig
from pacman.maze import Maze, MazeFactory
# Item / ItemKind / GameView imported lazily to avoid circular import:
# game → render → renderer → game.


class PlayState(Enum):
    """High-level play state of a run."""

    PAUSE = auto()
    RUN = auto()
    CHEATED = auto()
    WIN = auto()
    LOSE = auto()


class GameLevel:
    """Generate the maze and list of Item for one level.

    Reserved for future expansion (entities placement, etc.).
    """

    def __init__(self, level: LevelConfig) -> None:
        self.level = level


class PacmanPlay:
    """Owns the current run: level, score, lives and maze generation."""

    def __init__(self, config: Config) -> None:
        self.config: Config = config
        self.reporter: Reporter = Reporter("Game")

        self.level: int = 1
        self.score: int = 0
        self.state: PlayState = PlayState.PAUSE

        self.time: int = 0
        self.lvl_len: int = 0
        self.current_life: int = 0

        # Populated by play_maze()
        self.maze: Maze | None = None
        self.items: list = []

        self.__setup()

    def report_level(self) -> None:
        """Log current level, lives and score."""
        self.reporter.info(
            f"Level: {self.level} - Lives: {self.current_life}"
            f" - Score: {self.score}"
        )

    def __setup(self) -> None:
        self.current_life = self.config.game.lives
        self.time = self.config.game.level_max_time
        self.lvl_len = len(self.config.levels)
        self.reporter.info("Game setup loaded")
        self.report_level()
        self.state = PlayState.RUN

        # Generate first level immediately so the maze is ready to show.
        self.play_maze()

    def up_score(self, score: int) -> None:
        """Add points to the current score."""
        self.score += score

    def up_level(self) -> bool:
        """Advance to the next level.

        Returns:
            False when the last level was cleared (player wins).
        """
        self.level += 1
        self.reporter.info("LEVEL UP")
        if self.level > self.lvl_len:
            self.state = PlayState.WIN
            self.reporter.info("=== You win ===")
            return False
        self.report_level()
        self.play_maze()
        return True

    def decrease_health(self) -> None:
        """Lose one life; switch to LOSE when no lives remain."""
        self.current_life -= 1
        if self.current_life <= 0:
            self.state = PlayState.LOSE
            self.reporter.info("=== You lose ===")

    def get_game_level(self) -> LevelConfig:
        """Return the LevelConfig for the current level index."""
        return self.config.levels[self.level - 1]

    @staticmethod
    def generate_items(
        maze: Maze,
        normal: int,
        super_count: int,
        *,
        pacgum_points: int = 10,
        super_points: int = 50,
        seed: int | None = None,
    ) -> list:
        """Place pacgums and super-pacgums on open maze cells.

        Super pacgums are placed first (preferring cells farther from
        the centre), then normal pacgums fill the remaining slots.
        Placement is deterministic when ``seed`` is given.
        """
        from pacman.render.view_model import Item, ItemKind

        reporter = Reporter("Items")
        open_cells = maze.open_cells()
        if not open_cells:
            reporter.warning("No open cells available for pacgums")
            return []

        rng = random.Random(seed)
        cx = (maze.width - 1) / 2.0
        cy = (maze.height - 1) / 2.0
        open_cells = sorted(
            open_cells,
            key=lambda c: -((c[0] - cx) ** 2 + (c[1] - cy) ** 2),
        )

        total_wanted = normal + super_count
        if total_wanted > len(open_cells):
            reporter.warning(
                f"Requested {total_wanted} items but only "
                f"{len(open_cells)} open cells — truncating"
            )
            super_count = min(super_count, len(open_cells))
            normal = min(normal, len(open_cells) - super_count)

        candidates = open_cells[: max(total_wanted * 2, len(open_cells))]
        rng.shuffle(candidates)

        items: list = []
        used: set[tuple[int, int]] = set()

        def _take(count: int, kind: ItemKind, points: int) -> None:
            taken = 0
            for cell in candidates:
                if taken >= count:
                    break
                if cell in used:
                    continue
                used.add(cell)
                items.append(
                    Item(x=cell[0], y=cell[1], type=kind, point=points)
                )
                taken += 1

        _take(super_count, ItemKind.SUPER_PACGUM, super_points)
        _take(normal, ItemKind.PACGUM, pacgum_points)

        reporter.info(
            f"Placed {sum(1 for i in items if i.type == ItemKind.PACGUM)} "
            f"pacgums + "
            f"{sum(1 for i in items if i.type == ItemKind.SUPER_PACGUM)} "
            f"super-pacgums on {len(open_cells)} open cells"
        )
        return items

    def play_maze(self) -> tuple:
        """Generate the maze and pacgums for the current level.

        Returns:
            ``(maze, items)`` ready for the viewer / game loop.
        """
        from pacman.render.maze_viewer import MazeViewer

        maze_factory = MazeFactory()
        current_level = self.get_game_level()
        maze = maze_factory.generate(current_level)

        normal = getattr(self.config.game, "pacgum_count", 30)
        super_count = 4
        pacgum_pts = self.config.scoring.pacgum
        super_pts = self.config.scoring.super_pacgum

        items = self.generate_items(
            maze,
            normal=normal,
            super_count=super_count,
            pacgum_points=pacgum_pts,
            super_points=super_pts,
            seed=current_level.seed,
        )

        self.maze = maze
        self.items = items

        self.reporter.info(
            f"Maze {maze.width}x{maze.height} ready "
            f"with {len(items)} collectibles"
        )

        # Terminal preview so you can verify without the pygame window.
        viewer = MazeViewer(
            maze=[list(row) for row in maze.grid],
            pacgums=items,
        )
        viewer.display_terminal()

        return maze, items

    def to_game_view(self):
        """Build a read-only GameView for the renderer."""
        from pacman.render.view_model import Direction, GameView, PacmanView

        if self.maze is None:
            self.play_maze()
        assert self.maze is not None

        grid = [list(row) for row in self.maze.grid]
        # Temporary Pac-Man spawn: first open cell
        open_cells = self.maze.open_cells()
        px, py = open_cells[0] if open_cells else (1, 1)

        return GameView(
            grid=grid,
            pacman=PacmanView(x=px, y=py, direction=Direction.RIGHT),
            ghosts=[],
            items=list(self.items),
            time=self.time,
            score=self.score,
            lives=self.current_life,
            level=self.level,
            cheated=self.state is PlayState.CHEATED,
        )
