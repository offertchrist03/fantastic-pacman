# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: trakotoz <trakotoz@student.42antananarivo  +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/10/17 14:30:32 by trakotoz          #+#    #+#              #
#    Updated: 2026/11/03 19:18:39 by trakotoz         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

NAME		:= pacman
PYPROJECT	:= pyproject.toml

SRC			:= pac-man.py
# Everything lint should check: the package and the entry script.
LINT_TARGETS := src $(SRC)
TEST		:= tests
LOG			:= log

LIB			:= lib
BUILD		:= build
DIST		:= dist
APP_DIR		:= $(DIST)/$(NAME)

PYTHON_INSTALL := python3

UV			:= uv
URUN		:= uv run
RM			:= rm -rf

CACHE		:= .cache
VENV		:= .venv-$(NAME)
# Python of the project venv (used by run and debug).
VENV_PY			:= $(VENV)/bin/python

# Default config path. `?=` only works if ARGS is NOT already defined, so the
# old `ARGS := ""` line is removed. Override with: make run ARGS=other.json
ARGS		?= data/config.json

export UV_PROJECT_ENVIRONMENT	:= $(VENV)
export UV_CACHE_DIR				:= $(CACHE)

# Color
C_RESET		:= \033[0m
C_GREEN		:= \033[032m
C_YELLOW	:= \033[33m
C_BLUE		:= \033[34m
C_MAGENTA	:= \033[35m

.PHONY: all install check \
	run debug test \
	lint lint-strict \
	clean fclean \
	add remove \
	re tree \
	help build \
	build-app run-app clean-app

help		:
	@ echo "$(C_BLUE)Usage: make [target] $(C_RESET)"
	@ echo "$(C_GREEN)make install$(C_RESET)        Install all the dependencies"
	@ echo "$(C_GREEN)make run$(C_RESET)            Run the Applications"
	@ echo "$(C_GREEN)make debug$(C_RESET)          Run under pdb"
	@ echo "$(C_GREEN)make test$(C_RESET)           Run all Applications test under pytest module"
	@ echo "$(C_GREEN)make lint$(C_RESET)           Run flake8 and mypy (standard version)"
	@ echo "$(C_GREEN)make lint-strict$(C_RESET)    Run flake8 and mypy (strict version)"
	@ echo "$(C_GREEN)make clean$(C_RESET)          Remove python and mypy cache"
	@ echo "$(C_GREEN)make fclean$(C_RESET)         clean + remove virtualenv/dist"
	@ echo "$(C_GREEN)make re$(C_RESET)             fclean + install (rebuild of the project)"
	@ echo "$(C_GREEN)make build$(C_RESET)          Build project as a distribution package"
	@ echo "$(C_GREEN)make build-app$(C_RESET)      Build project as a standalone distribution."
	@ echo "$(C_GREEN)make clean-app$(C_RESET)      Remove project standalone distribution executable."


all			: install


check		:
	@ echo "$(C_BLUE)> Check all dependencies ...$(C_RESET)"
	@ command -v $(PYTHON_INSTALL) > /dev/null 2>&1 || { \
		echo "$(C_YELLOW)Error: $(PYTHON_INSTALL) is not installed$(C_RESET)"; \
		exit 1; \
	}
	@ command -v $(UV) > /dev/null 2>&1 || { \
		echo "$(C_YELLOW)Error: $(UV) is not installed$(C_RESET)"; \
		exit 1; \
	}


install		: check
	@ echo "$(C_BLUE)> Project Installation/Syncronization ...$(C_RESET)"
	@ $(UV) sync


# pac-man.py adds ./src to sys.path itself, so PYTHONPATH is not needed.
# `make run` now uses the venv if it exists, else the system python3.
run			: install
	@ echo "$(C_BLUE)> Launch Project ...$(C_RESET)"
	@ if [ -x "$(VENV_PY)" ]; then \
		$(VENV_PY) $(SRC) $(ARGS); \
	else \
		$(PYTHON_INSTALL) $(SRC) $(ARGS); \
	fi


# $(DEBUGGER) and $(MAIN_FILE) were never defined; use pdb on the real script.
debug		: install
	@ echo "$(C_BLUE)> Launch Project (debug mode) ...$(C_RESET)"
	@ $(VENV_PY) -m pdb $(SRC) $(ARGS)


test		: install
	@ echo "$(C_BLUE)> Launch Project Test ...$(C_RESET)"
	@ PYTHONPATH=src $(URUN) pytest $(TEST)


lint		: install
	@ echo "$(C_BLUE)> Project readability, lint standard ...$(C_RESET)"
	@ $(URUN) flake8 $(LINT_TARGETS)
	@ $(URUN) mypy $(LINT_TARGETS) --warn-return-any \
		--warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs


lint-strict	: install
	@ echo "$(C_BLUE)> Project readability, lint strict ...$(C_RESET)"
	@ $(URUN) flake8 $(LINT_TARGETS)
	@ $(URUN) mypy $(LINT_TARGETS) --strict


clean		:
	@ echo "$(C_BLUE)> Remove python cache$(C_RESET)"
	@ find . -name "__pycache__" -type d -exec $(RM) {} +
	@ find . -name ".mypy_cache" -type d -exec $(RM) {} +
	@ find . -name ".pytest_cache" -type d -exec $(RM) {} +
	@ find . -name "*.pyc" -type f -exec $(RM) {} +


fclean		: clean
	@ echo "$(C_BLUE)> Remove project generated file$(C_RESET)"
	@ $(RM) $(VENV) $(LOG)


re			: fclean all


add			: check
	@ echo "$(C_BLUE)> Add dependencies: $(DEP)$(C_RESET)"
	@ $(UV) add $(DEP)


remove		: check
	@ echo "$(C_BLUE)> Remove dependencies: $(DEP)$(C_RESET)"
	@ $(UV) remove $(DEP)


tree		: check
	@ $(UV) tree


build		: check
	@ $(UV) build --out-dir $(LIB)


# $(INSTALLER) was undefined and the flags were duplicated; call pyinstaller directly.
build-app	: install
	@ echo "$(C_BLUE)> Build standalone application ...$(C_RESET)"
	@ $(URUN) pyinstaller --clean --noconfirm $(NAME).spec


run-app		:
	@ echo "$(C_BLUE)> Launch standalone application ...$(C_RESET)"
	@ ./$(APP_DIR)/$(NAME) $(APP_DIR)/_internal/data/configuration.json


clean-app	:
	@ echo "$(C_BLUE)> Remove standalone build files ...$(C_RESET)"
	@ $(RM) $(DIST) $(BUILD)
