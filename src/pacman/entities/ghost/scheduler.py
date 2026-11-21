"""Timer that switches the ghosts between scatter and chase phases."""

import time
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

    The clock is real time (``time.monotonic``), counted from the
    creation of the scheduler, and follows the ``SCHEDULER`` timeline.

    Attributes:
        mode: Current ``GhostState`` (SCATTER or CHASE).
    """

    def __init__(self) -> None:
        """Start the clock in the first SCATTER phase."""
        self.__mode: GhostState = GhostState.SCATTER
        self.__phase_index: int = 0
        self.__start: float = time.monotonic()
        self.__reporer: Reporter = Reporter("Scheduler")

    @property
    def mode(self) -> GhostState:
        """Current mode, brought up to date on every access.

        Reading it advances the timeline first, and logs a message if
        the mode changed.
        """
        self.__update_phase()
        return self.__mode

    def __update_phase(self) -> None:
        """Move along the timeline according to the elapsed time.

        Phases whose duration has passed are skipped, and the clock is
        re-anchored on the start of the current phase. The END phase
        maps to SCATTER and is never left. Logs the new mode when it
        differs from the previous one.
        """
        now = time.monotonic()
        elapsed = now - self.__start
        current: GhostState = self.__mode

        if self.__phase_index >= len(SCHEDULER) - 1:
            return

        while (
            self.__phase_index < len(SCHEDULER) - 1
            and elapsed >= SCHEDULER[self.__phase_index][1]
        ):
            elapsed -= SCHEDULER[self.__phase_index][1]
            self.__phase_index += 1

        self.__start = now - elapsed

        phase = SCHEDULER[self.__phase_index][0]
        self.__mode = (
            GhostState.CHASE
            if phase == Phase.CHASE
            else GhostState.SCATTER
        )
        if current != self.__mode:
            label: str = (
                "CHASE" if self.__mode == GhostState.CHASE else "SCATTER"
            )
            self.__reporer.info(f"Mode {label}")
