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
