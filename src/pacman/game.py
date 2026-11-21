"""Game orchestration: levels, score, lives, entities and the game loop.

Time model (fixed step, independent of the frame rate)
------------------------------------------------------
The renderer calls ``update(dt)`` once per frame with the elapsed
seconds. Each entity owns a ``_Stepper`` that accumulates ``dt``. One
"step" = one cell = one GLIDE of ``interval`` seconds:

* at the start of a glide the entity decides its next cell
  (``entity.update()``) and the drawn position slides toward it;
* at the end of the glide the entity is visually ON that cell: this is
  the moment where Pac-Man eats what is there.

So what you see and what the rules do always agree (a pacgum disappears
exactly when Pac-Man reaches it). Ghost hits are tested every frame on
the DRAWN positions (distance), so two sprites can never cross each other
without touching, whatever their speeds.

``to_game_view()`` exposes those drawn (fractional) positions.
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
from pacman.entities.ghost.base import Ghost
from pacman.entities.ghost.mode import GhostState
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
    """High-level play state of a run.

    Attributes:
        PAUSE: Not running yet.
        RUN: Normal play.
        CHEATED: Play with cheat mode on (ghosts cannot hurt Pac-Man).
        WIN: Every level was cleared.
        LOSE: No lives left, or time ran out.
    """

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
    """Fixed-step clock of one entity.

    Attributes:
        entity: The entity this clock drives.
        src: Cell where the current glide started.
        acc: Seconds elapsed in the current glide.
        cooldown: Seconds left frozen (ghost waiting in its house).
        interval: Duration of the current glide, in seconds.
    """

    entity: Entity
    src: Position           # cell where the current glide started
    acc: float = 0.0        # seconds elapsed in the current glide
    cooldown: float = 0.0   # seconds left frozen (ghost waiting in house)
    # Duration of the CURRENT glide. Kept here so that a speed change
    # (frightened ghosts) only applies to the NEXT glide: changing it
    # mid-glide would make the sprite jump.
    interval: float = 0.2


class GameLevel:
    """Placeholder for one level (it only stores the level config).

    Reserved for future expansion (entities placement, etc.).

    Attributes:
        level: Settings of the level.
    """

    def __init__(self, level: LevelConfig) -> None:
        """Store the level settings.

        Args:
            level: Settings of the level.
        """
        self.level = level


class PacmanPlay:
    """Owns the current run: level, score, lives, entities, game loop.

    Attributes:
        PACMAN_STEP_S: Seconds Pac-Man takes to cross one cell.
        GHOST_STEP_S: Seconds a normal ghost takes to cross one cell.
        FRIGHTENED_STEP_S: Same for a frightened (edible) ghost.
        EATEN_STEP_S: Same for eyes heading back to the house.
        HIT_RADIUS: Distance in tiles under which a contact happens.
        READY_FREEZE_S: "Get ready" pause after a (re)spawn, in seconds.
        GHOST_RESPAWN_S: Wait of an eaten ghost in its house, in seconds.
        MAX_DT: Longest frame time the game will simulate, in seconds.
        config: Loaded game configuration.
        reporter: Logger of the game.
        level: Current level number, starting at 1.
        score: Current score.
        state: Current ``PlayState``.
        time: Seconds left on the current level.
        lvl_len: Total number of levels.
        current_life: Lives left.
        maze: Maze of the current level (None before the first one).
        items: Collectibles of the current level.
        pacman: Pac-Man entity.
        ghosts: Ghost entities.
    """

    # --- tuning (seconds per cell). Move to Config when you want. ---
    PACMAN_STEP_S: float = 0.22       # ~4.5 cells / second
    GHOST_STEP_S: float = 0.26
    FRIGHTENED_STEP_S: float = 0.36   # frightened ghosts are slower
    EATEN_STEP_S: float = 0.12        # eyes return home faster
    HIT_RADIUS: float = 0.6           # tiles between centres = contact
    READY_FREEZE_S: float = 1.5       # "get ready" pause after (re)spawn
    GHOST_RESPAWN_S: float = 3.0      # an eaten ghost waits in its house
    # A long frame (window drag, breakpoint) must not run dozens of steps.
    MAX_DT: float = 0.1

    def __init__(self, config: Config) -> None:
        """Build a run and generate its first level.

        Args:
            config: Loaded game configuration (lives, timers, scoring
                and levels).

        Raises:
            MazeError: If the maze of the first level cannot be
                generated.
        """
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
        # Ghosts eaten during the current power pellet stay normal after
        # respawn (even while the pellet timer is still running).
        self._eaten_this_power: set[int] = set()

        self.__setup()

    # Run lifecycle
    def report_level(self) -> None:
        """Log current level, lives and score."""
        self.reporter.info(
            f"Level: {self.level} - Lives: {self.current_life}"
            f" - Score: {self.score}"
        )

    def __setup(self) -> None:
        """Read the number of levels, then start the first run."""
        self.lvl_len = len(self.config.levels)
        self.reporter.info("Game setup loaded")
        self.restart()

    def restart(self) -> None:
        """Start a brand new run (also used after WIN / LOSE).

        Resets level, score, lives and clock, then generates level 1.
        """
        self.level = 1
        self.score = 0
        self.current_life = self.config.game.lives
        self.time = float(self.config.game.level_max_time)
        self.state = PlayState.RUN
        self.report_level()
        # Generates the maze, the items and the entities.
        self.play_maze()

    def up_score(self, score: int) -> None:
        """Add points to the current score.

        Args:
            score: Points to add.
        """
        self.score += score

    def up_level(self) -> bool:
        """Advance to the next level.

        Builds the next level, or switches to WIN when the last one was
        already cleared.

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
        """Return the settings of the current level.

        Returns:
            The ``LevelConfig`` at the current level index.
        """
        return self.config.levels[self.level - 1]

    def toggle_cheat(self) -> None:
        """RUN <-> CHEATED. While cheating, ghosts cannot hurt Pac-Man."""
        if self.state is PlayState.RUN:
            self.state = PlayState.CHEATED
        elif self.state is PlayState.CHEATED:
            self.state = PlayState.RUN
        self._eaten_this_power.clear()   # fresh start for the new mode
        self._sync_fright()

    def steer(self, direction: Direction) -> None:
        """Player input: where Pac-Man should go next (buffered).

        Ignored unless the run is active.

        Args:
            direction: Wanted direction, in view terms.
        """
        if self.pacman is not None and self._is_running():
            self.pacman.set_desired_direction(_TO_ENTITY[direction])
            # Standing still (no glide running): react now instead of
            # waiting for the next tick, otherwise starting feels laggy.
            step = self._pac_step
            if step is not None and step.src == self.pacman.position:
                step.acc = max(step.acc, step.interval)

    def _is_running(self) -> bool:
        """Tell whether the run is active (RUN or CHEATED).

        Returns:
            True when the game logic should advance.
        """
        return self.state in (PlayState.RUN, PlayState.CHEATED)

    # Level generation
    @staticmethod
    def generate_items(
        maze: Maze,
        normal: int,
        super_count: int,
        *,
        pacgum_points: int = 10,
        super_points: int = 50,
        seed: int | None = None,
    ) -> list[Item]:
        """Place pacgums and super-pacgums on open maze cells.

        Super pacgums sit on the open cell nearest each maze corner
        (same targets as the ghosts). Any extras go on the farthest
        remaining open cells. Normal pacgums fill the rest; their
        placement is deterministic when ``seed`` is given.

        Args:
            maze: Maze to fill.
            normal: Wanted number of normal pacgums. It is cut down to
                the number of free open cells, with a warning.
            super_count: Wanted number of super pacgums.
            pacgum_points: Score of a normal pacgum.
            super_points: Score of a super pacgum.
            seed: Seed used to shuffle the normal pacgum positions.

        Returns:
            The generated ``Item`` objects (empty if the maze has no
            open cell).
        """
        reporter = Reporter("Items")
        open_cells = maze.open_cells()
        if not open_cells:
            reporter.warning("No open cells available for pacgums")
            return []

        items: list[Item] = []
        used: set[tuple[int, int]] = set()
        w, h = maze.width, maze.height
        cx = (w - 1) / 2.0
        cy = (h - 1) / 2.0

        def _nearest(target: tuple[int, int]) -> tuple[int, int]:
            """Find the open cell closest to a target position.

            Args:
                target: Wanted ``(x, y)`` position.

            Returns:
                The nearest open cell (Manhattan distance, ties broken
                by row then column).
            """
            tx, ty = target
            return min(
                open_cells,
                key=lambda c: (abs(c[0] - tx) + abs(c[1] - ty), c[1], c[0]),
            )

        # One super per corner (ghost-style targets).
        corners = ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))
        for target in corners:
            if len(used) >= super_count:
                break
            cell = _nearest(target)
            if cell in used:
                continue
            used.add(cell)
            items.append(
                Item(
                    x=cell[0],
                    y=cell[1],
                    type=ItemKind.SUPER_PACGUM,
                    point=super_points,
                )
            )

        # Extra supers (if super_count > unique corners): farthest from centre.
        if len(used) < super_count:
            far = sorted(
                (c for c in open_cells if c not in used),
                key=lambda c: -((c[0] - cx) ** 2 + (c[1] - cy) ** 2),
            )
            for cell in far:
                if len(used) >= super_count:
                    break
                used.add(cell)
                items.append(
                    Item(
                        x=cell[0],
                        y=cell[1],
                        type=ItemKind.SUPER_PACGUM,
                        point=super_points,
                    )
                )

        remaining = [c for c in open_cells if c not in used]
        if normal > len(remaining):
            reporter.warning(
                f"Requested {normal} pacgums but only "
                f"{len(remaining)} open cells left — truncating"
            )
            normal = len(remaining)

        rng = random.Random(seed)
        rng.shuffle(remaining)
        for cell in remaining[:normal]:
            items.append(
                Item(
                    x=cell[0],
                    y=cell[1],
                    type=ItemKind.PACGUM,
                    point=pacgum_points,
                )
            )

        reporter.info(
            f"Placed {sum(1 for i in items if i.type == ItemKind.PACGUM)} "
            f"pacgums + "
            f"{sum(1 for i in items if i.type == ItemKind.SUPER_PACGUM)} "
            f"super-pacgums on {len(open_cells)} open cells"
        )
        return items

    def play_maze(self) -> tuple[Maze, list[Item]]:
        """Generate the maze, pacgums and entities for the current level.

        Also resets the level clock.

        Returns:
            ``(maze, items)`` ready for the viewer / game loop.

        Raises:
            MazeError: If the maze of the level cannot be generated.
        """
        maze_factory = MazeFactory()
        current_level = self.get_game_level()
        maze = maze_factory.generate(current_level)

        normal = current_level.pacgum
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
        # viewer = MazeViewer(maze=self._grid, pacgums=items)
        # viewer.display_terminal()

        return maze, items

    def _spawn_entities(self) -> None:
        """Create Pac-Man + ghosts for the current maze and reset timers."""
        assert self.maze is not None
        pacman, ghosts, self._scheduler = create_entities(self.maze)
        self.pacman = pacman
        self.ghosts = list(ghosts)
        self._pac_step = _Stepper(
            pacman, pacman.position, interval=self.PACMAN_STEP_S
        )
        self._ghost_steps = [
            _Stepper(g, g.position, interval=self.GHOST_STEP_S)
            for g in self.ghosts
        ]
        self._power_left = 0.0
        self._freeze = self.READY_FREEZE_S
        self._eaten_this_power.clear()

        # An item generated exactly under the spawn cell could only be
        # eaten by coming back; consume it silently (no points).
        under = self._item_at.pop(pacman.position, None)
        if under is not None:
            under.eaten = True

        # Cheat mode survives a level change: new ghosts start frightened.
        self._sync_fright()

    def _reset_positions(self) -> None:
        """After losing a life: everyone back home, short pause."""
        assert self.pacman is not None and self._pac_step is not None
        self.pacman.reset()
        self._pac_step.src = self.pacman.position
        self._pac_step.acc = 0.0
        self._pac_step.interval = self.PACMAN_STEP_S
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            ghost.reset()
            step.src = ghost.position
            step.acc = 0.0
            step.cooldown = 0.0
            step.interval = self.GHOST_STEP_S
        self._power_left = 0.0
        self._freeze = self.READY_FREEZE_S
        self._eaten_this_power.clear()
        self._sync_fright()

    # Game loop
    def update(self, dt: float) -> None:
        """Advance the game by ``dt`` seconds (call once per frame).

        Does nothing unless the run is active. ``dt`` is clamped
        between 0 and ``MAX_DT``. The "get ready" pause, the level
        clock, the power-pellet clock, every entity and the ghost
        collisions are handled in that order.

        Args:
            dt: Seconds since the previous frame.
        """
        if not self._is_running() or self._pac_step is None:
            return
        dt = min(max(dt, 0.0), self.MAX_DT)

        # "Get ready" pause: nothing moves and the level clock waits.
        if self._freeze > 0.0:
            self._freeze = max(0.0, self._freeze - dt)
            return
        if self._power_left <= 0:
            self._scheduler.update(dt)

        # Level clock. Time over = run lost.
        self.time = max(0.0, self.time - dt)
        if self.time <= 0.0:
            self.state = PlayState.LOSE
            self.reporter.info("=== Time over ===")
            return

        # Power-pellet clock.
        if self._power_left > 0.0:
            self._power_left = max(0.0, self._power_left - dt)
        self._sync_fright()

        # Pac-Man first, then ghosts. Iterate over a copy: a level change
        # inside the loop replaces the steppers (and we stop right after).
        for stepper in [self._pac_step, *self._ghost_steps]:
            if not self._run_stepper(stepper, dt):
                return

        # Ghost contact, tested on the drawn positions (see docstring).
        self._check_collisions()
        # A ghost whose house cooldown ended during this frame must be
        # frightened right away (cheat / power), not one frame late.
        self._sync_fright()

    def _interval(self, stepper: _Stepper) -> float:
        """Give the seconds per cell for an entity right now.

        Args:
            stepper: Clock of the entity.

        Returns:
            Glide duration: depends on the ghost state, or the Pac-Man
            speed for any non-ghost entity.
        """
        entity = stepper.entity
        if isinstance(entity, Ghost):
            if entity.state is GhostState.EATEN:
                return self.EATEN_STEP_S
            if entity.state is GhostState.FRIGHTENED:
                return self.FRIGHTENED_STEP_S
            return self.GHOST_STEP_S
        return self.PACMAN_STEP_S

    def _run_stepper(self, step: _Stepper, dt: float) -> bool:
        """Advance one entity's glide(s) by ``dt``.

        Args:
            step: Clock of the entity to advance.
            dt: Seconds to advance by.

        Returns:
            False if the round was interrupted (level cleared, game
            over): the caller must stop updating.
        """
        is_pacman = step is self._pac_step

        # A ghost waiting in its house only counts its cooldown down.
        # When the timer expires, release it so it can leave.
        if not is_pacman and step.cooldown > 0.0:
            step.cooldown = max(0.0, step.cooldown - dt)
            step.acc = 0.0
            if step.cooldown <= 0.0 and isinstance(step.entity, Ghost):
                step.entity.release()
            return True

        step.acc += dt
        while step.acc >= step.interval:
            step.acc -= step.interval

            # 1) The glide that was running just ended: the entity is now
            #    visually ON its logic cell. Pac-Man eats here, so the
            #    pacgum vanishes exactly when he reaches it.
            if is_pacman and self._collect(step.entity.position):
                return False

            # 1b) Eaten ghost is visually back in its house: start the
            #     respawn wait (checked HERE, after the last glide played,
            #     so the eyes do not teleport onto the final cell).
            if (
                not is_pacman
                and isinstance(step.entity, Ghost)
                and step.entity.state is GhostState.EATEN
                and step.entity.position == step.entity.house
            ):
                step.acc = 0.0
                step.src = step.entity.position
                cooldown = float(self.get_game_level().respawn_cooldown)
                if cooldown > 0.0:
                    step.cooldown = cooldown
                else:
                    step.entity.release()   # no wait configured
                break

            # 2) Start the next glide: speed is chosen now (a ghost that
            #    just became frightened slows down from the next cell),
            #    then the entity picks its next cell.
            step.interval = self._interval(step)
            step.src = step.entity.position
            was_eaten = isinstance(step.entity, Ghost) and step.entity.state is GhostState.EATEN
            step.entity.update()
        return True

    # Rules: items, power, collisions
    def _collect(self, pos: Position) -> bool:
        """Eat the item on a cell, if there is one.

        Adds its points, starts the power-up for a super pacgum, and
        moves to the next level once no normal pacgum is left.

        Args:
            pos: Cell Pac-Man is standing on.

        Returns:
            True if the level was cleared by this item.
        """
        item = self._item_at.pop(pos, None)
        if item is None:
            return False
        item.eaten = True          # the viewer stops drawing it
        self.up_score(item.point)
        if item.type is ItemKind.SUPER_PACGUM:
            self._start_power()
        # level clear when no normal pacgums left (supers optional)
        if not any(i.type is ItemKind.PACGUM for i in self._item_at.values()):
            self.up_level()
            return True
        return False

    def _start_power(self) -> None:
        """Super pacgum: ghosts become edible for ``power_duration`` s."""
        self._power_left = float(self.config.game.power_duration)
        # New pellet: ghosts already out in the maze are edible again,
        # including ones eaten under a previous pellet. Ghosts still away
        # (eyes / waiting in the house) are re-added by ``_sync_fright``
        # and so still respawn normal.
        self._eaten_this_power.clear()
        self._sync_fright()

    def _sync_fright(self) -> None:
        """Make every ghost's state match the rules, every frame.

        Ghosts are frightened (edible) while a power pellet is active OR
        while cheat mode is on. A ghost eaten during the current pellet
        or cheat session stays normal after it leaves the house, until
        the next pellet or cheat session.
        """
        power_on = self._power_left > 0.0
        cheat_on = self.state is PlayState.CHEATED
        # Ghosts still out of play: eyes going home or waiting in the house.
        homebound = {
            id(g)
            for g, st in zip(self.ghosts, self._ghost_steps)
            if st.cooldown > 0.0 or g.state is GhostState.EATEN
        }
        # They must come out NORMAL, even if a pellet is eaten meanwhile.
        self._eaten_this_power |= homebound
        if not power_on and not cheat_on:
            # Nothing edible anymore: forget everyone except the homebound
            # ones (they keep their immunity for the next pellet).
            self._eaten_this_power &= homebound
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            # Eyes returning home or waiting in the house stay non-edible.
            if step.cooldown > 0.0 or ghost.state is GhostState.EATEN:
                continue
            eaten = id(ghost) in self._eaten_this_power
            # A ghost eaten during this pellet / cheat session stays
            # normal after respawn, even while the others are edible.
            should_scare = (cheat_on or power_on) and not eaten
            if should_scare and ghost.state is not GhostState.FRIGHTENED:
                ghost.frighten()
            elif not should_scare and ghost.state is GhostState.FRIGHTENED:
                ghost.calm()

    def _claimed_by_others(self, step: _Stepper) -> set[Position]:
        """Cells that the other ghosts occupy or are leaving.

        Each ghost claims its logic cell AND the cell its current glide
        started from. Claiming both keeps the DRAWN sprites at least one
        tile apart (two unit segments of the grid with distinct end
        points are never closer than 1), so they never overlap visually.

        Args:
            step: Clock of the ghost asking, which is left out.

        Returns:
            Positions claimed by every other ghost.
        """
        claimed: set[Position] = set()
        for other in self._ghost_steps:
            if other is not step:
                claimed.add(other.src)
                claimed.add(other.entity.position)
        return claimed

    def _free_cell_near(
        self, origin: Position, claimed: set[Position]
    ) -> Position:
        """Find the closest open cell to ``origin`` that is not claimed.

        Args:
            origin: Position to search around.
            claimed: Cells that must not be returned.

        Returns:
            The nearest free open cell (Manhattan distance, ties broken
            by row then column), or ``origin`` if every cell is claimed.
        """
        assert self.maze is not None
        cells = sorted(
            self.maze.open_cells(),
            key=lambda c: (
                abs(c[0] - origin[0]) + abs(c[1] - origin[1]), c[1], c[0]
            ),
        )
        for cell in cells:
            if cell not in claimed:
                return cell
        return origin

    def _check_collisions(self) -> bool:
        """Pac-Man vs ghosts, on the DRAWN positions.

        Contact = centres closer than ``HIT_RADIUS`` tiles. Per frame an
        entity moves ~0.08 tile, far less than the radius, so contact can
        never be skipped, and two sprites crossing each other (swap) are
        caught naturally.

        Returns:
            True if the round stops (life lost / game over).
        """
        assert self._pac_step is not None
        px, py = self._lerp(self._pac_step)
        for ghost, step in zip(self.ghosts, self._ghost_steps):
            # Waiting in house or eyes returning home: no collision.
            if step.cooldown > 0.0 or ghost.state is GhostState.EATEN:
                continue
            gx, gy = self._lerp(step)
            if math.hypot(gx - px, gy - py) >= self.HIT_RADIUS:
                continue

            if ghost.state is GhostState.FRIGHTENED:
                # Pac-Man eats the ghost: points, then eyes path home.
                # Cooldown starts only after the ghost arrives at its house
                # (see _run_stepper). It respawns normal even if the power
                # pellet is still on.
                self.up_score(self.config.scoring.ghost)
                ghost.eaten()
                self._eaten_this_power.add(id(ghost))

                step.src = ghost.position
                step.acc = 0.0
                step.interval = self.EATEN_STEP_S
                # Do NOT set cooldown here — ghost must travel home first.
            elif self.state is PlayState.CHEATED:
                continue                      # invincible
            else:
                self.decrease_health()
                if self._is_running():
                    self._reset_positions()
                return True
        return False

    # Read-only snapshot for the renderer
    @staticmethod
    def _lerp(step: _Stepper) -> tuple[float, float]:
        """Drawn position: how far the entity is through its glide.

        ``acc / interval`` goes 0 -> 1 from the glide's start cell to the
        entity's logic cell, so it arrives exactly when the glide ends.

        Args:
            step: Clock of the entity.

        Returns:
            The ``(x, y)`` drawn position, in tile units.
        """
        t = min(1.0, step.acc / step.interval) if step.interval > 0 else 1.0
        x0, y0 = step.src
        x1, y1 = step.entity.position
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t

    def to_game_view(self) -> GameView:
        """Build a read-only GameView (cheap: call it every frame).

        If no level exists yet, one is generated first.

        Returns:
            A snapshot with the drawn (fractional) positions, the
            items and the HUD values.
        """
        if self.maze is None or self._pac_step is None:
            self.play_maze()
        assert self.pacman is not None and self._pac_step is not None

        px, py = self._lerp(self._pac_step)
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
            gx, gy = self._lerp(step)
            ghost_views.append(
                GhostView(
                    name=ghost.name.lower(),
                    x=gx,
                    y=gy,
                    point=self.config.scoring.ghost,
                    respawn_cooldown=step.cooldown,
                    edible=ghost.state is GhostState.FRIGHTENED,
                    eaten=ghost.state is GhostState.EATEN,
                    direction=_TO_VIEW[ghost.get_entity_direction()],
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
