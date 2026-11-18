import time
from enum import Enum, auto
from .mode import GhostState
from ...cli import Reporter


class Phase(Enum):
    SCATTER = auto()
    CHASE = auto()
    END = auto()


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
    def __init__(self) -> None:
        self.__mode: GhostState = GhostState.SCATTER
        self.__phase_index: int = 0
        self.__start: float = time.monotonic()
        self.__reporer: Reporter = Reporter("Scheduler")

    @property
    def mode(self) -> GhostState:
        self.__update_phase()
        return self.__mode

    def __update_phase(self) -> None:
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
            self.__reporer.info(
                "Mode "
                f"{
                    'CHASE' if self.__mode == GhostState.CHASE
                    else 'SCATTER'
                }"
            )
