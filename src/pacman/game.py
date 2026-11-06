"""Game orchestration: levels, score, lives, entities and the game loop.

Time model (fixed step, independent of the frame rate)
------------------------------------------------------
The renderer calls ``update(dt)`` once per frame with the elapsed
seconds. Each entity owns a ``_Stepper`` that accumulates ``dt`` and, every
time it reaches the entity's step interval, calls ``entity.update()``
ONCE (= one cell). So:

* speed is "seconds per cell" (``PACMAN_STEP_S`` ...), not "cells per frame";
* a slow frame runs several steps in a row instead of slowing the game;
* collisions are checked after EVERY single step, so two entities can
  never swap cells without being detected.

``to_game_view()`` turns the discrete logic positions into fractional
positions (interpolation) so the renderer can draw smooth movement.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum, auto

from pacman.cli import Reporter
from pacman.config import Config, LevelConfig
from pacman.entities import create_entities
from pacman.entities import Pacman as PacmanEntity
from pacman.entities.entity import Entity, EntityDirection, Position
from pacman.entities.ghost.base import Ghost, GhostState
from pacman.maze import Maze, MazeFactory
# Safe at module level: ``pacman.render.__init__`` only loads config and
# view_model eagerly (``Renderer`` is lazy), so there is no import cycle.
from pacman.render.view_model import (
    Direction,
    GameView,
    GhostView,
    Item,
    ItemKind,
    PacmanView,
)


class PlayState(Enum):
    """High-level play state of a run."""

    PAUSE = auto()
    RUN = auto()
    CHEATED = auto()
    WIN = auto()
    LOSE = auto()


# View direction (what the renderer/keyboard speaks) <-> entity direction.
_TO_ENTITY: dict[Direction, EntityDirection] = {
    Direction.UP: EntityDirection.UP,
    Direction.DOWN: EntityDirection.DOWN,
    Direction.LEFT: EntityDirection.LEFT,
    Direction.RIGHT: EntityDirection.RIGHT,
}
_TO_VIEW: dict[EntityDirection, Direction] = {
    v: k for k, v in _TO_ENTITY.items()
}


@dataclass
class _Stepper:
    """Fixed-step clock of one entity."""

    entity: Entity
    src: Position           # cell the entity was on before its last step
    acc: float = 0.0        # seconds accumulated toward the next step
    cooldown: float = 0.0   # seconds left frozen (ghost waiting in house)


class GameLevel:
    """Generate the maze and list of Item for one level.

    Reserved for future expansion (entities placement, etc.).
    """

    def __init__(self, level: LevelConfig) -> None:
        self.level = level


class PacmanPlay:
    """Owns the current run: level, score, lives, entities, game loop."""

    # --- tuning (seconds per cell). Move to Config when you want. ---
    PACMAN_STEP_S: float = 0.14
    GHOST_STEP_S: float = 0.18
    FRIGHTENED_STEP_S: float = 0.26   # frightened ghosts are slower
    READY_FREEZE_S: float = 1.5       # "get ready" pause after (re)spawn
    GHOST_RESPAWN_S: float = 3.0      # an eaten ghost waits in its house
    # A long frame (window drag, breakpoint) must not run dozens of steps.
    MAX_DT: float = 0.1

    def __init__(self, config: Config) -> None:
        self.config: Config = config
        self.reporter: Reporter = Reporter("Game")

        self.level: int = 1
        self.score: int = 0
        self.state: PlayState = PlayState.PAUSE

        self.time: float = 0.0   # seconds left on this level
        self.lvl_len: int = 0
        self.current_life: int = 0

        # Populated by play_maze()
        self.maze: Maze | None = None
        self.items: list[Item] = []
        self.pacman: PacmanEntity | None = None
        self.ghosts: list[Ghost] = []

        self._grid: list[list[int]] = []          # cached for the viewer
        self._item_at: dict[Position, Item] = {}  # uneaten items by cell
        self._pac_step: _Stepper | None = None
        self._ghost_steps: list[_Stepper] = []
        self._power_left: float = 0.0
        self._freeze: float = 0.0

        self.__setup()

    # ------------------------------------------------------------------
    # Run lifecycle
    # ------------------------------------------------------------------

    def report_level(self) -> None:
        """Log current level, lives and score."""
        self.reporter.info(
            f"Level: {self.level} - Lives: {self.current_life}"
            f" - Score: {self.score}"
        )

    def __setup(self) -> None:
        self.lvl_len = len(self.config.levels)
        self.reporter.info("Game setup loaded")
        self.restart()

    def restart(self) -> None:
        """Start a brand new run (also used after WIN / LOSE)."""
        self.level = 1
        self.score = 0
        self.current_life = self.config.game.lives
        self.time = float(self.config.game.level_max_time)
        self.state = PlayState.RUN
        self.report_level()
        # Generates the maze, the items and the entities.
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

    def toggle_cheat(self) -> None:
        """RUN <-> CHEATED. While cheating, ghosts cannot hurt Pac-Man."""
        if self.state is PlayState.RUN:
            self.state = PlayState.CHEATED
        elif self.state is PlayState.CHEATED:
            self.state = PlayState.RUN

    def steer(self, direction: Direction) -> None:
        """Player input: where Pac-Man should go next (buffered)."""
        if self.pacman is not None and self._is_running():
            self.pacman.set_desired_direction(_TO_ENTITY[direction])

    def _is_running(self) -> bool:
        return self.state in (PlayState.RUN, PlayState.CHEATED)

    # ------------------------------------------------------------------
    # Level generation
    # ------------------------------------------------------------------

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
        _take(normal, ItemKind.PACGUM, points=pacgum_points)

        reporter.info(
            f"Placed {sum(1 for i in items if i.type == ItemKind.PACGUM)} "
            f"pacgums + "
            f"{sum(1 for i in items if i.type == ItemKind.SUPER_PACGUM)} "
            f"super-pacgums on {len(open_cells)} open cells"
        )
        return items

    def play_maze(self) -> tuple:
        """Generate the maze, pacgums and entities for the current level.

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
        # Built ONCE per level: the viewer caches its wall layer by the
        # identity of this list, so it must not be rebuilt every frame.
        self._grid = [list(row) for row in maze.grid]
        self._item_at = {(it.x, it.y): it for it in items}
        self._spawn_entities()
        self.time = float(self.config.game.level_max_time)

        self.reporter.info(
            f"Maze {maze.width}x{maze.height} ready "
            f"with {len(items)} collectibles"
        )

        # Terminal preview so you can verify without the pygame window.
        viewer = MazeViewer(maze=self._grid, pacgums=items)
        viewer.display_terminal()

        return maze, items

    def _spawn_entities(self) -> None:
        """Create Pac-Man + ghosts for the current maze and reset timers."""
        assert self.maze is not None
        pacman, ghosts = create_entities(self.maze)
        self.pacman = pacman
        self.ghosts = list(ghosts)
        self._pac_step = _Stepper(pacman, pacman.position)
        self._ghost_steps = [_Stepper(g, g.position) for g in self.ghosts]
        self._power_left = 0.0
        self._freeze = self.READY_FREEZE_S

        # An item generated exactly under the spawn cell could only be
        # eaten by coming back; consume it silently (no points).
        under = self._item_at.pop(pacman.position, None)
        if under is not None:
            under.eaten = True

    def _reset_positions(self) -> None:
        """After losing a life: everyone back home, short pause."""
        assert self.pacman is not None and self._pac_step is not None
        self.pacman.reset()
        self._pac_step.src = self.pacman.position
        self._pac_step.acc = 0.0
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            ghost.reset()
            step.src = ghost.position
            step.acc = 0.0
            step.cooldown = 0.0
        self._power_left = 0.0
        self._freeze = self.READY_FREEZE_S

    # ------------------------------------------------------------------
    # Game loop
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """Advance the game by ``dt`` seconds (call once per frame)."""
        if not self._is_running() or self._pac_step is None:
            return
        dt = min(max(dt, 0.0), self.MAX_DT)

        # "Get ready" pause: nothing moves and the level clock waits.
        if self._freeze > 0.0:
            self._freeze = max(0.0, self._freeze - dt)
            return

        # Level clock. Time over = run lost.
        self.time = max(0.0, self.time - dt)
        if self.time <= 0.0:
            self.state = PlayState.LOSE
            self.reporter.info("=== Time over ===")
            return

        # Power-pellet clock.
        if self._power_left > 0.0:
            self._power_left = max(0.0, self._power_left - dt)
            if self._power_left == 0.0:
                self._end_power()

        # Pac-Man first, then ghosts. Iterate over a copy: a level change
        # inside the loop replaces the steppers (and we stop right after).
        for stepper in [self._pac_step, *self._ghost_steps]:
            if not self._run_stepper(stepper, dt):
                return

    def _interval(self, stepper: _Stepper) -> float:
        """Seconds per cell for this entity right now."""
        entity = stepper.entity
        if isinstance(entity, Ghost):
            if entity.state is GhostState.FRIGHTENED:
                return self.FRIGHTENED_STEP_S
            return self.GHOST_STEP_S
        return self.PACMAN_STEP_S

    def _run_stepper(self, step: _Stepper, dt: float) -> bool:
        """Run every step that is due for one entity.

        Returns:
            False if the round was interrupted (life lost, level
            cleared, game over): the caller must stop updating.
        """
        is_pacman = step is self._pac_step

        # A ghost waiting in its house only counts its cooldown down.
        if not is_pacman and step.cooldown > 0.0:
            step.cooldown = max(0.0, step.cooldown - dt)
            step.acc = 0.0
            return True

        step.acc += dt
        interval = self._interval(step)
        while step.acc >= interval:
            step.acc -= interval
            step.src = step.entity.position
            step.entity.update()

            # Pac-Man eats where he lands; clearing the board ends the round.
            if is_pacman and self._collect(step.entity.position):
                return False
            # Checked after EVERY step => no swapping through each other.
            if self._check_collisions():
                return False
            if not self._is_running():
                return False

            # The ghost may have just been eaten / frightened.
            if not is_pacman and step.cooldown > 0.0:
                break
            interval = self._interval(step)
        return True

    # ------------------------------------------------------------------
    # Rules: items, power, collisions
    # ------------------------------------------------------------------

    def _collect(self, pos: Position) -> bool:
        """Eat the item on ``pos``. Returns True if the level is cleared."""
        item = self._item_at.pop(pos, None)
        if item is None:
            return False
        item.eaten = True          # the viewer stops drawing it
        self.up_score(item.point)
        if item.type is ItemKind.SUPER_PACGUM:
            self._start_power()
        if not self._item_at:      # last pacgum eaten
            self.up_level()
            return True
        return False

    def _start_power(self) -> None:
        """Super pacgum: ghosts become edible for ``power_duration`` s."""
        self._power_left = float(self.config.game.power_duration)
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            if step.cooldown == 0.0:   # ghosts in the house stay normal
                ghost.frighten()

    def _end_power(self) -> None:
        for ghost in self.ghosts:
            ghost.calm()

    def _check_collisions(self) -> bool:
        """Resolve Pac-Man vs ghosts. Returns True if the round stops."""
        assert self.pacman is not None
        pac = self.pacman.position
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            if step.cooldown > 0.0 or ghost.position != pac:
                continue

            if ghost.state is GhostState.FRIGHTENED:
                # Pac-Man eats the ghost: points, then back to its house.
                self.up_score(self.config.scoring.ghost)
                ghost.reset()
                step.src = ghost.position
                step.acc = 0.0
                step.cooldown = self.GHOST_RESPAWN_S
            elif self.state is PlayState.CHEATED:
                continue           # invincible
            else:
                self.decrease_health()
                if self._is_running():
                    self._reset_positions()
                return True
        return False

    # ------------------------------------------------------------------
    # Read-only snapshot for the renderer
    # ------------------------------------------------------------------

    @staticmethod
    def _lerp(step: _Stepper, interval: float) -> tuple[float, float]:
        """Position between the previous and the current cell.

        ``acc / interval`` is the progress toward the NEXT step, so the
        drawn entity glides from ``src`` to its logic cell and arrives
        just as the following step happens (it lags the logic by at most
        one step, which is invisible in practice).
        """
        t = min(1.0, step.acc / interval) if interval > 0 else 1.0
        x0, y0 = step.src
        x1, y1 = step.entity.position
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t

    def to_game_view(self) -> GameView:
        """Build a read-only GameView (cheap: call it every frame)."""
        if self.maze is None or self._pac_step is None:
            self.play_maze()
        assert self.pacman is not None and self._pac_step is not None

        px, py = self._lerp(self._pac_step, self.PACMAN_STEP_S)
        pacman_view = PacmanView(
            x=px,
            y=py,
            direction=_TO_VIEW[self.pacman.get_entity_direction()],
            moving=self.pacman.moving and self._freeze == 0.0,
            vulnerable=(
                self._power_left <= 0.0
                and self.state is not PlayState.CHEATED
            ),
            respawn_cooldown=self._freeze,
        )

        ghost_views: list[GhostView] = []
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            gx, gy = self._lerp(step, self._interval(step))
            ghost_views.append(
                GhostView(
                    name=ghost.name.lower(),
                    x=gx,
                    y=gy,
                    point=self.config.scoring.ghost,
                    respawn_cooldown=step.cooldown,
                    edible=ghost.state is GhostState.FRIGHTENED,
                )
            )

        return GameView(
            grid=self._grid,   # same list object every frame (cache key)
            pacman=pacman_view,
            ghosts=ghost_views,
            items=self.items,  # same Item objects: `eaten` is live
            time=math.ceil(self.time),
            score=self.score,
            lives=self.current_life,
            level=self.level,
            cheated=self.state is PlayState.CHEATED,
        )
