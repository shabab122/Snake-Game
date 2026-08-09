"""Shared configuration and grid helpers for the Snake game."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Collection


CELL_SIZE = 20
BOARD_COLUMNS = 30
BOARD_ROWS = 30
BOARD_WIDTH = BOARD_COLUMNS * CELL_SIZE
BOARD_HEIGHT = BOARD_ROWS * CELL_SIZE
HUD_HEIGHT = 72
WINDOW_WIDTH = BOARD_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT + HUD_HEIGHT

@dataclass(frozen=True, slots=True)
class Difficulty:
    """Movement-speed settings for one difficulty level."""

    label: str
    starting_speed: int
    max_speed: int
    speed_up_every: int


DIFFICULTIES = {
    "easy": Difficulty("Easy", starting_speed=7, max_speed=14, speed_up_every=5),
    "normal": Difficulty(
        "Normal", starting_speed=9, max_speed=20, speed_up_every=4
    ),
    "hard": Difficulty("Hard", starting_speed=12, max_speed=25, speed_up_every=3),
}
DEFAULT_DIFFICULTY = "normal"

# Backward-compatible aliases for code that used the original single difficulty.
STARTING_SPEED = DIFFICULTIES[DEFAULT_DIFFICULTY].starting_speed
MAX_SPEED = DIFFICULTIES[DEFAULT_DIFFICULTY].max_speed
SPEED_UP_EVERY = DIFFICULTIES[DEFAULT_DIFFICULTY].speed_up_every


@dataclass(frozen=True, slots=True)
class Point:
    """One cell on the game grid, measured in cells rather than pixels."""

    x: int
    y: int


def random_free_cell(
    occupied: Collection[Point], rng: random.Random | None = None
) -> Point | None:
    """Return a random unoccupied board cell, or ``None`` if the board is full."""

    occupied_cells = set(occupied)
    free_cells = [
        Point(x, y)
        for y in range(BOARD_ROWS)
        for x in range(BOARD_COLUMNS)
        if Point(x, y) not in occupied_cells
    ]
    if not free_cells:
        return None

    random_source = rng if rng is not None else random
    return random_source.choice(free_cells)
