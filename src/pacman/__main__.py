"""Command-line entry point for the Pacman application."""

from .core import Pacman


def main() -> None:
    """Run the program, handling interrupts and unexpected errors."""
    try:
        program: Pacman = Pacman()
        program.run()

    except (KeyboardInterrupt, EOFError):
        print("\n=== Program Stopped ===\n")

    except Exception as e:
        print("Unexpected Error:", e)
        print("\n=== Program Stopped ===\n")


if __name__ == "__main__":
    main()
