"""Call point for the Pacman application."""

from pacman import Pacman


def main() -> None:
    """Run the program, handling interrupts and unexpected errors."""
    program: Pacman = Pacman()
    program.run()


if __name__ == "__main__":
    main()
