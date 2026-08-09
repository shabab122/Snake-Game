"""Tests for movement and board logic that should never regress."""

import random
from pathlib import Path
import tempfile
import unittest

from data import config
from data.config import Point
from data.snake import Snake
from data.storage import PreferenceStore


class SnakeTests(unittest.TestCase):
    def test_snake_moves_one_cell(self) -> None:
        snake = Snake()
        starting_head = snake.head

        snake.move()

        self.assertEqual(snake.head, Point(starting_head.x + 1, starting_head.y))

    def test_snake_rejects_reverse_direction(self) -> None:
        snake = Snake()

        snake.change_direction(-1, 0)
        snake.move()

        self.assertEqual(snake.direction, (1, 0))

    def test_snake_can_start_in_any_valid_direction(self) -> None:
        snake = Snake()

        snake.reset((-1, 0))
        snake.move()

        self.assertEqual(snake.direction, (-1, 0))
        self.assertEqual(snake.body[1].x, snake.head.x + 1)

    def test_snake_turns_and_wraps_at_edge(self) -> None:
        snake = Snake()
        snake.body = [
            Point(config.BOARD_COLUMNS - 1, 3),
            Point(config.BOARD_COLUMNS - 2, 3),
            Point(config.BOARD_COLUMNS - 3, 3),
        ]

        snake.move()

        self.assertEqual(snake.head, Point(0, 3))

    def test_growth_adds_exactly_one_segment(self) -> None:
        snake = Snake()
        starting_length = len(snake.body)

        snake.grow()
        snake.move()

        self.assertEqual(len(snake.body), starting_length + 1)

    def test_collision_checks_the_entire_body(self) -> None:
        snake = Snake()
        snake.body = [Point(4, 4), Point(4, 5), Point(4, 4), Point(3, 4)]

        self.assertTrue(snake.has_self_collision())
        self.assertTrue(snake.occupies(Point(3, 4)))


class BoardTests(unittest.TestCase):
    def test_food_location_is_not_occupied(self) -> None:
        occupied = {Point(0, 0), Point(1, 0), Point(2, 0)}

        location = config.random_free_cell(occupied, random.Random(7))

        self.assertIsNotNone(location)
        self.assertNotIn(location, occupied)

    def test_full_board_has_no_free_location(self) -> None:
        occupied = {
            Point(x, y)
            for y in range(config.BOARD_ROWS)
            for x in range(config.BOARD_COLUMNS)
        }

        self.assertIsNone(config.random_free_cell(occupied))


class DifficultyTests(unittest.TestCase):
    def test_each_difficulty_has_safe_speed_settings(self) -> None:
        previous_starting_speed = 0
        for difficulty in config.DIFFICULTIES.values():
            self.assertGreater(difficulty.starting_speed, previous_starting_speed)
            self.assertGreaterEqual(difficulty.max_speed, difficulty.starting_speed)
            self.assertGreater(difficulty.speed_up_every, 0)
            previous_starting_speed = difficulty.starting_speed


class PreferenceStoreTests(unittest.TestCase):
    def test_high_score_survives_a_restart(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            store = PreferenceStore(path)

            self.assertTrue(store.record_high_score("normal", 12))
            reloaded = PreferenceStore(path)

            self.assertEqual(reloaded.get_high_score("normal"), 12)

    def test_lower_score_never_replaces_best_score(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            store = PreferenceStore(path)

            store.record_high_score("hard", 9)
            store.record_high_score("hard", 4)

            self.assertEqual(PreferenceStore(path).get_high_score("hard"), 9)

    def test_preferences_survive_a_restart(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            store = PreferenceStore(path)

            store.set_sound_enabled(False)
            store.set_selected_difficulty("easy")
            reloaded = PreferenceStore(path)

            self.assertFalse(reloaded.sound_enabled)
            self.assertEqual(reloaded.selected_difficulty, "easy")

    def test_invalid_save_file_uses_safe_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            path.write_text("not valid json", encoding="utf-8")

            store = PreferenceStore(path)

            self.assertEqual(store.get_high_score("normal"), 0)
            self.assertTrue(store.sound_enabled)
            self.assertEqual(store.selected_difficulty, config.DEFAULT_DIFFICULTY)

    def test_invalid_field_types_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            path.write_text(
                '{"high_scores":{"easy":true},"sound_enabled":1,'
                '"selected_difficulty":[]}',
                encoding="utf-8",
            )

            store = PreferenceStore(path)

            self.assertEqual(store.get_high_score("easy"), 0)
            self.assertTrue(store.sound_enabled)
            self.assertEqual(store.selected_difficulty, config.DEFAULT_DIFFICULTY)


if __name__ == "__main__":
    unittest.main()
