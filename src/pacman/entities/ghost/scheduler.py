"""Timer that switches the ghosts between scatter and chase phases."""

# NOTE: `import time` (HEAD) is removed on purpose. main no longer reads the
# real clock: the game loop feeds the elapsed time through update(dt).
from enum import Enum, auto
from .mode import GhostState
from ...cli import Reporter


class Phase(Enum):
    """Phase of the scheduler timeline.

    Attributes:
        SCATTER: Ghosts patrol their home area.
        CHASE: Ghosts hunt Pac-Man.
        END: Last, endless phase after the timed ones.
    """

    SCATTER = auto()
    CHASE = auto()
    END = auto()


# Timeline of ``(phase, duration in seconds)``, played in order.
SCHEDULER: tuple[tuple[Phase, float], ...] = (
    (Phase.SCATTER, 7.0),
    (Phase.CHASE, 21.0),
    (Phase.SCATTER, 7.0),
    (Phase.CHASE, 21.0),
    (Phase.SCATTER, 5.0),
    (Phase.CHASE, 41.0),
    (Phase.SCATTER, 5.0),
    (Phase.CHASE, 50.0),
    (Phase.END, float("inf"))
)


class GhostScheduler:
    """Tells the ghosts whether to scatter or chase, based on elapsed time.

    The clock is driven by the caller: ``update(dt)`` adds ``dt`` seconds
    and follows the ``SCHEDULER`` timeline. Pausing the game therefore
    pauses the scheduler too.

    Attributes:
        mode: Current ``GhostState`` (SCATTER or CHASE).
    """

    def __init__(self) -> None:
        """Start the clock in the first SCATTER phase."""
        self.__mode: GhostState = GhostState.SCATTER
        self.__phase_index: int = 0
        self.__elapsed: float = 0.0
        self.__reporer: Reporter = Reporter("Scheduler")

    @property
    def mode(self) -> GhostState:
        """Current mode. Pure getter: it no longer advances the timeline."""
        return self.__mode

    def update(self, dt: float) -> None:
        """Advance the timeline by ``dt`` seconds.

        Phases whose duration has passed are skipped, carrying the
        leftover time into the next one. The END phase is never left.
        Logs the new mode when it differs from the previous one.

        Args:
            dt: Seconds elapsed since the previous call.
        """
        if self.__phase_index >= len(SCHEDULER) - 1:
            return

        self.__elapsed += dt
        while (
            self.__phase_index < len(SCHEDULER) - 1
            and self.__elapsed >= SCHEDULER[self.__phase_index][1]
        ):
            self.__elapsed -= SCHEDULER[self.__phase_index][1]
            self.__phase_index += 1

        phase: Phase = SCHEDULER[self.__phase_index][0]
        new_mode: GhostState = (
            GhostState.CHASE
            if phase == Phase.CHASE
            else GhostState.SCATTER
        )
        if new_mode != self.__mode:
            self.__mode = new_mode
            self.__reporer.info(f"Mode {new_mode.name}")
