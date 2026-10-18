"""Timestamped log messages."""

from ..utils import Syntax
from datetime import datetime


class Reporter:
    """Prints timestamped, color-coded log messages to the console."""

    def __init__(
        self,
        source: str,
        parent: "Reporter | None" = None
    ) -> None:
        """Initialize the reporter's message prefixes for a given source.

        Args:
            source (str): Name of the component emitting log messages.
        """
        tmp: str = (
            f"[{source}]" if parent is None
            else f"{parent.source}[{source}]"
        )
        self.source: str = Syntax.BOLD + Syntax.MAGENTA + f"{tmp}"
        self.minfo: str = Syntax.BOLD + Syntax.BLUE + "[INFO]" + Syntax.RESET
        self.mwarning: str = (
            Syntax.BOLD + Syntax.YELLOW +
            "[WARNING]" + Syntax.RESET
        )
        self.merror: str = Syntax.BOLD + Syntax.RED + "[ERROR]" + Syntax.RESET

    def child(self, source: str) -> "Reporter":
        """Create a new reporter as a child.

        Args:
            source (str): Name of the new child.

        Returns:
            The new reporter instance.

        """
        return Reporter(source, parent=self)

    def info(self, msg: str) -> None:
        """Print an informational message.

        Args:
            msg (str): Message to print.
        """
        print(f"--- {self.__time()}{self.source} - {self.minfo} {msg}")

    def warning(self, msg: str) -> None:
        """Print a warning message.

        Args:
            msg (str): Message to print.
        """
        print(f"--- {self.__time()}{self.source} - {self.mwarning} {msg}")

    def error(self, err: Exception) -> None:
        """Print an error message.

        Args:
            err (Exception): exception to print.
        """
        print(
            f"--- {self.__time()}{self.source} "
            f"- {self.merror} {type(err).__name__}: {err}"
        )

    def __time(self) -> str:
        """Format the current time for use in log messages.

        Returns:
            str: The dimmed, bracketed current time.
        """
        current_time = datetime.now().time()
        return f"{Syntax.DIM}[{current_time}]{Syntax.RESET}"
