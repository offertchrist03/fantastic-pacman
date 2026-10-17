"""Command-line entry point for the Pacman application."""

from pacman import Pacman


def main() -> None:
    """Run the program, handling interrupts and unexpected errors."""
    try:
        program: Pacman = Pacman()
        program.run()

    except (KeyboardInterrupt, EOFError):
        print("\n=== Program Exited ===\n")

    except Exception as e:
        print("Unexpected Error:", e)


if __name__ == "__main__":
    main()
