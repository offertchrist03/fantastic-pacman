from .game import Pacman


def main() -> None:
    try:
        game: Pacman = Pacman()
        game.run()

    except (KeyboardInterrupt, EOFError):
        print(f"=== Program Stopped ===")

    except Exception as e:
        print(f"Unexpected Error: {e}")
        print(f"=== Program Stopped ===")


if __name__ == "__main__":
    main()
