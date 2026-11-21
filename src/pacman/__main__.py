"""Entry point of the game: ``python -m pacman`` runs it."""

from pacman import Pacman


def pac_run() -> None:
    """Run the Pac-Man application.

    Have fun 😁!
    """
    program: Pacman = Pacman()
    program.run()


if __name__ == "__main__":
    pac_run()
