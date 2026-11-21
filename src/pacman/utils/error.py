"""Exception types used throughout the application."""


class PacmanError(Exception):
    """Base exception for all application-specific errors."""

    pass


class ArgumentError(PacmanError):
    """Raised when the given argument is invalid."""

    pass


class ParserError(PacmanError):
    """Raised when file fails to parse."""

    pass


class MazeError(PacmanError):
    """Raised when a maze failed for Pacman."""

    pass


class EntityError(PacmanError):
    """Raised when entity hit a problems."""

    pass


class AlgoError(PacmanError):
    """Raised when an algo failed to compute."""

    pass
