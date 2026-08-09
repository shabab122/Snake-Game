"""Snake movement, growth, collision, and rendering logic."""

from __future__ import annotations

import pygame

from data import config
from data.config import Point


Direction = tuple[int, int]


class Snake:
    """A grid-based snake whose head is always the first body element."""

    def __init__(self) -> None:
        self.reset()

    @property
    def head(self) -> Point:
        return self.body[0]

    def reset(self, direction: Direction = (1, 0)) -> None:
        """Return the snake to its initial position and direction."""

        valid_directions = {(0, -1), (0, 1), (-1, 0), (1, 0)}
        if direction not in valid_directions:
            raise ValueError("direction must be a single horizontal or vertical step")

        center_x = config.BOARD_COLUMNS // 2
        center_y = config.BOARD_ROWS // 2
        dx, dy = direction
        self.body = [
            Point(center_x, center_y),
            Point(center_x - dx, center_y - dy),
            Point(center_x - (2 * dx), center_y - (2 * dy)),
        ]
        self.direction = direction
        self._pending_direction: Direction = self.direction
        self._growth_pending = 0

    def change_direction(self, x: int, y: int) -> None:
        """Queue a valid direction while preventing an instant 180-degree turn."""

        requested = (x, y)
        valid_directions = {(0, -1), (0, 1), (-1, 0), (1, 0)}
        if requested not in valid_directions:
            return

        opposite = (-self.direction[0], -self.direction[1])
        if requested != opposite:
            self._pending_direction = requested

    def move(self) -> None:
        """Advance the snake by one cell and wrap at each board edge."""

        self.direction = self._pending_direction
        dx, dy = self.direction
        next_head = Point(
            (self.head.x + dx) % config.BOARD_COLUMNS,
            (self.head.y + dy) % config.BOARD_ROWS,
        )
        self.body.insert(0, next_head)

        if self._growth_pending:
            self._growth_pending -= 1
        else:
            self.body.pop()

    def grow(self) -> None:
        """Increase the snake length by one cell on the next move."""

        self._growth_pending += 1

    def has_self_collision(self) -> bool:
        """Return whether the head overlaps any other body segment."""

        return self.head in self.body[1:]

    def occupies(self, point: Point) -> bool:
        """Return whether any part of the snake occupies ``point``."""

        return point in self.body

    def show(self, surface: pygame.Surface, offset_y: int = 0) -> None:
        """Draw the snake with a distinct head and rounded body segments."""

        for index, point in enumerate(self.body):
            color = (91, 219, 133) if index == 0 else (55, 185, 105)
            rect = pygame.Rect(
                point.x * config.CELL_SIZE + 2,
                point.y * config.CELL_SIZE + offset_y + 2,
                config.CELL_SIZE - 4,
                config.CELL_SIZE - 4,
            )
            pygame.draw.rect(surface, color, rect, border_radius=5)
