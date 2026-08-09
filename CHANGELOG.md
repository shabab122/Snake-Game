# Version history

## 2.0.0-final — Final edition

- Added Easy, Normal, and Hard difficulty selection.
- Added a mouse- and keyboard-friendly main menu.
- Added persistent best scores stored separately for each difficulty.
- Added persistent sound and difficulty preferences.
- Added generated sound effects with an `M` mute control.
- Added safe audio fallback for systems without an audio device.
- Added a reproducible PyInstaller configuration and Linux build script.
- Expanded automated coverage for persistence and difficulty configuration.
- Updated the interface, controls, packaging, and troubleshooting guide.

## 1.1.0 — Compatibility update

- Replaced the regular Pygame dependency with `pygame-ce` for Python 3.14
  compatibility and prebuilt Linux wheels.

## 1.0.0 — Completed core game

- Added start, pause, game-over, and victory states.
- Added safe food placement, complete collision checks, score tracking, and
  controlled speed progression.
- Added WASD controls, restart controls, installation instructions, and core
  logic tests.
