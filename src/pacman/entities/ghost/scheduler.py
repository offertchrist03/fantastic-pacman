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
        self.__elapsed: float = 0.0
        self.__reporer: Reporter = Reporter("Scheduler")

    @property
    def mode(self) -> GhostState:
        return self.__mode

    def update(self, dt: float) -> None:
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
