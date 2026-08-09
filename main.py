"""Entry point for the final desktop Snake game."""

from __future__ import annotations

from enum import Enum, auto
import sys

import pygame

from data import config
from data.audio import SoundManager
from data.food import Food
from data.snake import Snake
from data.storage import PreferenceStore


class GameState(Enum):
    START = auto()
    RUNNING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    WON = auto()


class SnakeGame:
    """Own the game loop, state transitions, persistence, audio, and UI."""

    BACKGROUND = (13, 21, 31)
    BOARD_BACKGROUND = (18, 30, 43)
    GRID_COLOR = (27, 43, 58)
    CARD = (24, 39, 54)
    TEXT = (229, 237, 245)
    MUTED_TEXT = (157, 174, 190)
    ACCENT = (91, 219, 133)
    ACCENT_DARK = (46, 128, 81)
    DIFFICULTY_ORDER = ("easy", "normal", "hard")

    def __init__(self, preference_store: PreferenceStore | None = None) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode(
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        )
        pygame.display.set_caption("Snake Game — Final Edition")
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("arial", 46, bold=True)
        self.heading_font = pygame.font.SysFont("arial", 27, bold=True)
        self.body_font = pygame.font.SysFont("arial", 19)
        self.small_font = pygame.font.SysFont("arial", 15)

        self.preferences = preference_store or PreferenceStore()
        self.difficulty_key = self.preferences.selected_difficulty
        self.difficulty = config.DIFFICULTIES[self.difficulty_key]
        self.high_score = self.preferences.get_high_score(self.difficulty_key)
        self.sound = SoundManager(self.preferences.sound_enabled)

        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.state = GameState.START
        self.score = 0
        self.running = True

        self._difficulty_buttons: dict[str, pygame.Rect] = {}
        self._sound_button = pygame.Rect(0, 0, 0, 0)
        self._start_button = pygame.Rect(0, 0, 0, 0)

    @property
    def speed(self) -> int:
        """Return the current movement speed for the selected difficulty."""

        increase = self.score // self.difficulty.speed_up_every
        return min(self.difficulty.starting_speed + increase, self.difficulty.max_speed)

    def reset(self) -> None:
        """Start a new round using the selected difficulty."""

        self.snake.reset()
        self.food = Food(self.snake.body)
        self.score = 0
        self.state = GameState.RUNNING
        self.sound.play("start")

    def return_to_menu(self) -> None:
        self.snake.reset()
        self.food = Food(self.snake.body)
        self.score = 0
        self.state = GameState.START

    def run(self) -> None:
        try:
            while self.running:
                self.handle_events()
                if not self.running:
                    break
                if self.state is GameState.RUNNING:
                    self.update()
                self.draw()

                frame_rate = self.speed if self.state is GameState.RUNNING else 30
                self.clock.tick(frame_rate)
        finally:
            pygame.quit()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state is GameState.START:
                    self._handle_start_click(event.pos)
                continue

            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                self.running = False
            elif event.key == pygame.K_m:
                self._toggle_sound()
            elif self.state is GameState.START:
                self._handle_start_input(event.key)
            elif self.state is GameState.RUNNING:
                self._handle_running_input(event.key)
            elif self.state is GameState.PAUSED:
                self._handle_paused_input(event.key)
            elif self.state in (GameState.GAME_OVER, GameState.WON):
                self._handle_finished_input(event.key)

    def _handle_start_input(self, key: int) -> None:
        number_choices = {
            pygame.K_1: "easy",
            pygame.K_KP1: "easy",
            pygame.K_2: "normal",
            pygame.K_KP2: "normal",
            pygame.K_3: "hard",
            pygame.K_KP3: "hard",
        }
        if key in number_choices:
            self._select_difficulty(number_choices[key])
        elif key in (pygame.K_LEFT, pygame.K_a):
            self._cycle_difficulty(-1)
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self._cycle_difficulty(1)
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.reset()

    def _handle_start_click(self, position: tuple[int, int]) -> None:
        for difficulty_key, rect in self._difficulty_buttons.items():
            if rect.collidepoint(position):
                self._select_difficulty(difficulty_key)
                return
        if self._sound_button.collidepoint(position):
            self._toggle_sound()
        elif self._start_button.collidepoint(position):
            self.reset()

    def _handle_running_input(self, key: int) -> None:
        direction = self._direction_for_key(key)
        if direction is not None:
            self.snake.change_direction(*direction)
        elif key == pygame.K_p:
            self.state = GameState.PAUSED
            self.sound.play("pause")

    def _handle_paused_input(self, key: int) -> None:
        if key in (pygame.K_p, pygame.K_SPACE):
            self.state = GameState.RUNNING
            self.sound.play("start")
        elif key == pygame.K_r:
            self.reset()
        elif key == pygame.K_TAB:
            self.return_to_menu()

    def _handle_finished_input(self, key: int) -> None:
        if key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
            self.reset()
        elif key == pygame.K_TAB:
            self.return_to_menu()

    def _select_difficulty(self, difficulty_key: str) -> None:
        if difficulty_key == self.difficulty_key:
            return
        self.difficulty_key = difficulty_key
        self.difficulty = config.DIFFICULTIES[difficulty_key]
        self.high_score = self.preferences.get_high_score(difficulty_key)
        self.preferences.set_selected_difficulty(difficulty_key)
        self.sound.play("eat")

    def _cycle_difficulty(self, step: int) -> None:
        index = self.DIFFICULTY_ORDER.index(self.difficulty_key)
        next_key = self.DIFFICULTY_ORDER[
            (index + step) % len(self.DIFFICULTY_ORDER)
        ]
        self._select_difficulty(next_key)

    def _toggle_sound(self) -> None:
        enabled = self.sound.toggle()
        self.preferences.set_sound_enabled(enabled)

    @staticmethod
    def _direction_for_key(key: int) -> tuple[int, int] | None:
        controls = {
            pygame.K_UP: (0, -1),
            pygame.K_w: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_s: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_a: (-1, 0),
            pygame.K_RIGHT: (1, 0),
            pygame.K_d: (1, 0),
        }
        return controls.get(key)

    def update(self) -> None:
        self.snake.move()

        if self.snake.has_self_collision():
            self.state = GameState.GAME_OVER
            self.sound.play("game_over")
            return

        if self.snake.head == self.food.position:
            self.snake.grow()
            self.score += 1
            self.sound.play("eat")

            if self.score > self.high_score:
                self.high_score = self.score
                self.preferences.record_high_score(self.difficulty_key, self.score)

            if not self.food.randomize(self.snake.body):
                self.state = GameState.WON
                self.sound.play("win")

    def draw(self) -> None:
        self.screen.fill(self.BACKGROUND)
        self._draw_hud()
        self._draw_board()
        self.food.show(self.screen, config.HUD_HEIGHT)
        self.snake.show(self.screen, config.HUD_HEIGHT)

        if self.state is GameState.START:
            self._draw_start_overlay()
        elif self.state is GameState.PAUSED:
            self._draw_overlay(
                "Paused",
                "Press P or Space to continue",
                "R restart  •  Tab menu  •  M sound  •  Esc quit",
            )
        elif self.state is GameState.GAME_OVER:
            self._draw_overlay(
                "Game Over",
                f"Final score: {self.score}  •  Best: {self.high_score}",
                "R / Space play again  •  Tab difficulty menu",
            )
        elif self.state is GameState.WON:
            self._draw_overlay(
                "You Won!",
                f"Perfect score: {self.score}",
                "R / Space play again  •  Tab difficulty menu",
            )

        pygame.display.flip()

    def _draw_hud(self) -> None:
        score_text = self.heading_font.render(f"Score  {self.score}", True, self.TEXT)
        high_score_text = self.body_font.render(
            f"Best  {self.high_score}", True, self.MUTED_TEXT
        )
        status_text = self.small_font.render(
            f"{self.difficulty.label}  •  M Sound {'On' if self.sound.enabled else 'Off'}",
            True,
            self.MUTED_TEXT,
        )
        self.screen.blit(score_text, (20, 17))
        self.screen.blit(high_score_text, (185, 24))
        self.screen.blit(
            status_text,
            (config.WINDOW_WIDTH - status_text.get_width() - 20, 27),
        )

    def _draw_board(self) -> None:
        board_rect = pygame.Rect(
            0,
            config.HUD_HEIGHT,
            config.BOARD_WIDTH,
            config.BOARD_HEIGHT,
        )
        pygame.draw.rect(self.screen, self.BOARD_BACKGROUND, board_rect)

        for x in range(0, config.BOARD_WIDTH + 1, config.CELL_SIZE):
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (x, config.HUD_HEIGHT),
                (x, config.WINDOW_HEIGHT),
            )
        for y in range(config.HUD_HEIGHT, config.WINDOW_HEIGHT + 1, config.CELL_SIZE):
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (0, y),
                (config.BOARD_WIDTH, y),
            )

    def _draw_start_overlay(self) -> None:
        self._draw_board_shade()
        card = pygame.Rect(45, config.HUD_HEIGHT + 72, 510, 438)
        pygame.draw.rect(self.screen, self.CARD, card, border_radius=20)
        pygame.draw.rect(self.screen, self.ACCENT, card, width=2, border_radius=20)

        title = self.title_font.render("SNAKE", True, self.TEXT)
        subtitle = self.small_font.render(
            "FINAL EDITION  •  Choose your difficulty", True, self.MUTED_TEXT
        )
        self._blit_centered(title, card.top + 54)
        self._blit_centered(subtitle, card.top + 94)

        mouse_position = pygame.mouse.get_pos()
        button_y = card.top + 124
        button_width = 134
        gap = 14
        first_x = card.left + 40
        self._difficulty_buttons = {}

        for index, difficulty_key in enumerate(self.DIFFICULTY_ORDER):
            difficulty = config.DIFFICULTIES[difficulty_key]
            rect = pygame.Rect(
                first_x + index * (button_width + gap), button_y, button_width, 66
            )
            self._difficulty_buttons[difficulty_key] = rect
            selected = difficulty_key == self.difficulty_key
            hovered = rect.collidepoint(mouse_position)
            self._draw_button(
                rect,
                difficulty.label,
                selected=selected,
                hovered=hovered,
                secondary=f"{difficulty.starting_speed}–{difficulty.max_speed} speed",
            )

        hint = self.small_font.render(
            "Use 1 / 2 / 3 or Left / Right", True, self.MUTED_TEXT
        )
        self._blit_centered(hint, card.top + 215)

        sound_label = f"Sound: {'On' if self.sound.enabled else 'Off'}"
        if not self.sound.available:
            sound_label = "Sound: unavailable"
        self._sound_button = pygame.Rect(card.left + 40, card.top + 244, 200, 48)
        self._draw_button(
            self._sound_button,
            sound_label,
            selected=self.sound.enabled and self.sound.available,
            hovered=self._sound_button.collidepoint(mouse_position),
        )

        self._start_button = pygame.Rect(card.left + 254, card.top + 244, 216, 48)
        self._draw_button(
            self._start_button,
            "Start Game",
            selected=True,
            hovered=self._start_button.collidepoint(mouse_position),
        )

        controls = self.small_font.render(
            "Arrow keys / WASD move  •  P pause  •  M sound",
            True,
            self.MUTED_TEXT,
        )
        start_hint = self.body_font.render(
            "Press Space or Enter to start", True, self.TEXT
        )
        self._blit_centered(start_hint, card.top + 335)
        self._blit_centered(controls, card.top + 380)

    def _draw_button(
        self,
        rect: pygame.Rect,
        label: str,
        *,
        selected: bool,
        hovered: bool,
        secondary: str | None = None,
    ) -> None:
        if selected:
            background = self.ACCENT_DARK if not hovered else (55, 151, 95)
            border = self.ACCENT
            text_color = self.TEXT
        else:
            background = (31, 50, 67) if not hovered else (40, 64, 84)
            border = (67, 91, 111)
            text_color = self.TEXT

        pygame.draw.rect(self.screen, background, rect, border_radius=10)
        pygame.draw.rect(self.screen, border, rect, width=2, border_radius=10)

        label_surface = self.body_font.render(label, True, text_color)
        center_y = rect.centery if secondary is None else rect.centery - 9
        self.screen.blit(
            label_surface,
            (rect.centerx - label_surface.get_width() // 2,
             center_y - label_surface.get_height() // 2),
        )
        if secondary is not None:
            secondary_surface = self.small_font.render(
                secondary, True, self.MUTED_TEXT if not selected else self.TEXT
            )
            self.screen.blit(
                secondary_surface,
                (rect.centerx - secondary_surface.get_width() // 2, rect.centery + 10),
            )

    def _draw_overlay(self, title: str, message: str, hint: str) -> None:
        self._draw_board_shade()
        card = pygame.Rect(45, config.HUD_HEIGHT + 178, 510, 245)
        pygame.draw.rect(self.screen, self.CARD, card, border_radius=18)
        pygame.draw.rect(self.screen, self.ACCENT, card, width=2, border_radius=18)

        title_surface = self.title_font.render(title, True, self.TEXT)
        message_surface = self.body_font.render(message, True, self.TEXT)
        hint_surface = self.small_font.render(hint, True, self.MUTED_TEXT)

        self._blit_centered(title_surface, card.centery - 62)
        self._blit_centered(message_surface, card.centery + 12)
        self._blit_centered(hint_surface, card.centery + 60)

    def _draw_board_shade(self) -> None:
        shade = pygame.Surface(
            (config.BOARD_WIDTH, config.BOARD_HEIGHT), pygame.SRCALPHA
        )
        shade.fill((5, 10, 16, 185))
        self.screen.blit(shade, (0, config.HUD_HEIGHT))

    def _blit_centered(self, surface: pygame.Surface, center_y: int) -> None:
        self.screen.blit(
            surface,
            (
                (config.WINDOW_WIDTH - surface.get_width()) // 2,
                center_y - surface.get_height() // 2,
            ),
        )


def main() -> None:
    game = SnakeGame()
    if "--smoke-test" in sys.argv:
        game.draw()
        pygame.quit()
        return
    game.run()


if __name__ == "__main__":
    main()
