from pacman import Pacman


def main() -> None:
    try:
        pacman: Pacman = Pacman()
        pacman.run()

    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
