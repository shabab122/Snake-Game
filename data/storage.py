"""Small, defensive JSON store for scores and player preferences."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
from typing import Any

from data import config


def default_data_directory() -> Path:
    """Return the platform-appropriate directory for persistent game data."""

    override = os.environ.get("SNAKE_GAME_DATA_DIR")
    if override:
        return Path(override).expanduser()

    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / "SnakeGame"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "SnakeGame"

    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "snake-game"


class PreferenceStore:
    """Load and atomically save high scores and simple preferences.

    Invalid or inaccessible data never prevents the game from running. The
    store keeps an in-memory copy even when persistence is unavailable.
    """

    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else default_data_directory() / "save.json"
        self.high_scores = {key: 0 for key in config.DIFFICULTIES}
        self.sound_enabled = True
        self.selected_difficulty = config.DEFAULT_DIFFICULTY
        self.last_save_succeeded = True
        self._load()

    def _load(self) -> None:
        try:
            raw: Any = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return

        if not isinstance(raw, dict):
            return

        scores = raw.get("high_scores")
        if isinstance(scores, dict):
            for key in config.DIFFICULTIES:
                value = scores.get(key)
                if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                    self.high_scores[key] = value

        sound_enabled = raw.get("sound_enabled")
        if isinstance(sound_enabled, bool):
            self.sound_enabled = sound_enabled

        selected = raw.get("selected_difficulty")
        if isinstance(selected, str) and selected in config.DIFFICULTIES:
            self.selected_difficulty = selected

    def get_high_score(self, difficulty: str) -> int:
        return self.high_scores.get(difficulty, 0)

    def record_high_score(self, difficulty: str, score: int) -> bool:
        """Record a higher score and return whether persistent saving succeeded."""

        if difficulty not in config.DIFFICULTIES or score <= self.get_high_score(difficulty):
            return self.last_save_succeeded
        self.high_scores[difficulty] = max(0, int(score))
        return self.save()

    def set_sound_enabled(self, enabled: bool) -> bool:
        self.sound_enabled = bool(enabled)
        return self.save()

    def set_selected_difficulty(self, difficulty: str) -> bool:
        if difficulty not in config.DIFFICULTIES:
            raise ValueError(f"Unknown difficulty: {difficulty}")
        self.selected_difficulty = difficulty
        return self.save()

    def save(self) -> bool:
        payload = {
            "version": 1,
            "high_scores": self.high_scores,
            "sound_enabled": self.sound_enabled,
            "selected_difficulty": self.selected_difficulty,
        }
        temporary_path = self.path.with_name(f"{self.path.name}.tmp")

        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path.write_text(
                json.dumps(payload, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            temporary_path.replace(self.path)
        except OSError:
            self.last_save_succeeded = False
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
            return False

        self.last_save_succeeded = True
        return True
