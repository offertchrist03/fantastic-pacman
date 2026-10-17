from mazegenerator import MazeGenerator


def main() -> None:
    try:
        print("Welcome Pacman!!!")
        maze: MazeGenerator = MazeGenerator()
        v = maze.maze

        for x in v:
            print(x)

    except (KeyboardInterrupt, EOFError):
        print(f"=== Program Stopped ===")

    except Exception as e:
        print(f"Unexpected Error: {e}")
        print(f"=== Program Stopped ===")


if __name__ == "__main__":
    main()
