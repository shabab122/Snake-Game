"""Generated sound effects with graceful fallback when audio is unavailable."""

from __future__ import annotations

from array import array
import math

import pygame


class SoundManager:
    """Create small tones in memory, so the project needs no external assets."""

    SAMPLE_RATE = 22_050

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.available = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}

        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(
                    frequency=self.SAMPLE_RATE,
                    size=-16,
                    channels=1,
                    buffer=512,
                )
            self._sounds = {
                "start": self._tone(520, 0.09, 0.20),
                "eat": self._tone(760, 0.07, 0.22),
                "pause": self._tone(330, 0.08, 0.16),
                "game_over": self._tone(150, 0.32, 0.22),
                "win": self._tone(980, 0.38, 0.18),
            }
            self.available = True
        except (pygame.error, ValueError):
            # Some headless systems and computers without an audio device cannot
            # initialize SDL audio. Gameplay must remain fully available.
            self.available = False

    def _tone(self, frequency: float, duration: float, volume: float) -> pygame.mixer.Sound:
        mixer_config = pygame.mixer.get_init()
        sample_rate = mixer_config[0] if mixer_config is not None else self.SAMPLE_RATE
        channels = mixer_config[2] if mixer_config is not None else 1
        sample_count = max(1, int(sample_rate * duration))
        samples = array("h")
        for index in range(sample_count):
            progress = index / sample_count
            envelope = (1.0 - progress) ** 1.8
            sample = math.sin(2.0 * math.pi * frequency * index / sample_rate)
            value = int(32_767 * volume * envelope * sample)
            samples.extend([value] * channels)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name: str) -> None:
        if not self.enabled or not self.available:
            return
        sound = self._sounds.get(name)
        if sound is not None:
            sound.play()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        if self.enabled:
            self.play("start")
        return self.enabled
