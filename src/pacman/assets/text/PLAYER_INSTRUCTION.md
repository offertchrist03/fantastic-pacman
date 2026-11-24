# Instructions

Eat every pacgum in the maze, keep away from the ghosts, and clear all the levels before you run out of lives or time.

HOW TO PLAY

You start in the middle of the maze. The four ghosts start in the corners, and a super pacgum waits near each corner.

Eating a pacgum gives points. A level is cleared when no normal pacgum is left. You keep your score and your lives from level to level, but the timer starts again.

If a ghost touches you, you lose one life, everybody goes back to their start cell and the game waits a moment. With no lives left, or when the timer reaches zero, the game is over.

A super pacgum turns the ghosts white and slow for a few seconds. Eat them for bonus points. An eaten ghost goes back to its house and comes out again after a short wait.

The four ghosts do not hunt the same way. Blinky follows you. Pinky tries to cut you off. Inky mixes your position with Blinky's. Clyde chases you from far away but backs off when he is close.

CONTROLS

Main menu
ENTER: start a game
H or click HELP: this page
R: README
ESC: quit

In the game
Arrow keys or W A S D: move (a turn is remembered until a corner is free)
P or SPACE: pause and resume
C: cheat mode on and off
N: skip to the next level
ESC: give up and go back to the menu

Cheat mode: you cannot be hurt, the ghosts are always edible, and the maze turns orange. It is made for reviewers.

Game over and victory screens
Type your name (letters and digits, 10 characters at most), then ENTER to save your score, or ESC to leave without saving.

CONFIGURATION

The game is started with one JSON file: python3 pac-man.py config.json (make run uses data/config.json). Lines starting with # are comments. Anything missing or wrong is replaced by a default value and a warning is printed.

game: lives (3), level_max_time in seconds (90), power_duration in seconds (10)
scoring: pacgum (10), super_pacgum (20), ghost (50)
storage: highscore_filename, used_config, error_path
levels: at least 10 levels, each with width (15 to 42), height (15 to 21), seed, pacgum (number of pacgums) and respawn_cooldown (seconds a ghost waits after being eaten)

The first level always uses the same maze. The full list of options is in the README.

Good luck, and watch the corners.
