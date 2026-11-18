# fantastic-pacman
PAC-MAN

Test visual:
PYTHONPATH=src python -m pacman

## Instructions:
```bash
# Using the old way pip
# 1. Create a virtual environement
python -m venv .venv
source .venv/bin/activate # on linux

# 2. Install the requirements with the project links
pip install -e . --find-links ./lib/ # ./lib contain the default mazegenerator

# 3. Run the application
python pac-man.py <config.json>
```


## Resources:
- https://pacman.fandom.com/wiki/Ghost_(species)
- https://docs.python.org/3/library/heapq.html
- https://www.reddit.com/r/programming/comments/ccvvbm/pacman_ghost_ai_explained/
- https://freepacman.org/
