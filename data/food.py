"""Food placement and rendering for the Snake game."""

from __future__ import annotations

from typing import Collection

import pygame

from data import config
from data.config import Point


class Food:
    def __init__(self, occupied: Collection[Point]) -> None:
        position = config.random_free_cell(occupied)
        if position is None:
            raise ValueError("Cannot place food on a full board")
        self.position = position

    def randomize(self, occupied: Collection[Point]) -> bool:
        """Move food to a free cell; return ``False`` when the board is full."""

        position = config.random_free_cell(occupied)
        if position is None:
            return False
        self.position = position
        return True

    def show(self, surface: pygame.Surface, offset_y: int = 0) -> None:
        """Draw food as a bright, rounded square."""

        rect = pygame.Rect(
            self.position.x * config.CELL_SIZE + 2,
            self.position.y * config.CELL_SIZE + offset_y + 2,
            config.CELL_SIZE - 4,
            config.CELL_SIZE - 4,
        )
        pygame.draw.rect(surface, (255, 92, 116), rect, border_radius=7)
