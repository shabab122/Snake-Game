# Snake Game — Final Edition

A polished offline Snake game built with Python and Pygame Community Edition.
The snake wraps at the board edges, grows after eating food, and loses when its
head hits its own body.

## Final project status

Version `2.0.0-final` is complete for the intended standalone desktop-game
scope. It has no backend, database, login, or internet requirement.

Final features include:

- Start, pause, restart, game-over, and victory states
- Arrow-key and WASD movement
- Easy, Normal, and Hard difficulty modes
- Gradual, capped speed progression for every mode
- Separate persistent best score for every difficulty
- Generated sound effects and an `M` sound toggle
- Mouse and keyboard support on the main menu
- Safe full-body collision and food-placement logic
- Graceful behavior when audio or score saving is unavailable
- Automated tests and reproducible Linux executable packaging

## Requirements

- Python 3.10 or newer, including Python 3.14
- A 64-bit Linux, macOS, or Windows desktop environment

The project uses `pygame-ce`. It provides the normal `import pygame` module and
prebuilt packages for current Python versions.

## Run from source on Ubuntu/Linux

Open a terminal inside this project folder. Run each command separately:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

```bash
python main.py
```

## Run the included Linux executable

The final ZIP includes a ready-built 64-bit Linux executable. It does not need
Python, Pygame, or a virtual environment:

```bash
chmod +x dist/SnakeGame
```

```bash
./dist/SnakeGame
```

The included build is intended for modern 64-bit Ubuntu/Linux systems. If a
different Linux distribution reports a compatibility error, rebuild it locally
with `build_linux.sh` as described below.

## Run from source on Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py main.py
```

If PowerShell blocks activation, use the virtual-environment Python directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Controls

| Screen | Action | Keys or mouse |
| --- | --- | --- |
| Main menu | Select difficulty | `1`, `2`, `3`, Left/Right, or click |
| Main menu | Start | `Space`, `Enter`, or click **Start Game** |
| Any screen | Sound on/off | `M` |
| Playing | Move | Arrow keys or `W` `A` `S` `D` |
| Playing | Pause | `P` |
| Paused | Resume | `P` or `Space` |
| Paused/finished | Restart | `R` or `Space` |
| Paused/finished | Difficulty menu | `Tab` |
| Any screen | Quit | `Esc`, `Q`, or close the window |

## Saved scores and preferences

Scores are saved automatically after a new best score. The game stores only
local scores, the sound setting, and the last selected difficulty.

Default save locations:

- Linux: `~/.local/share/snake-game/save.json`
- macOS: `~/Library/Application Support/SnakeGame/save.json`
- Windows: `%APPDATA%\SnakeGame\save.json`

Set the `SNAKE_GAME_DATA_DIR` environment variable before starting the game to
use a different directory. An unreadable or corrupt save file is ignored safely.

## Build a standalone Linux executable

The build must be performed on Linux because PyInstaller executables are
platform-specific. Internet access is needed once to install build dependencies.

```bash
chmod +x build_linux.sh
```

```bash
./build_linux.sh
```

After a successful build, run:

```bash
./dist/SnakeGame
```

The executable contains Python and the game dependencies, so the destination
Linux computer does not need to install Python or Pygame. For best compatibility,
build on the oldest Linux distribution you intend to support.

## Run the tests

After installing the runtime requirements:

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
Snake-Game-Final/
├── data/
│   ├── audio.py        # In-memory sound generation and safe audio fallback
│   ├── config.py       # Board, difficulty, and free-cell configuration
│   ├── food.py         # Food placement and rendering
│   ├── snake.py        # Movement, growth, collision, and rendering
│   └── storage.py      # Persistent scores and preferences
├── tests/
│   └── test_game_logic.py
├── build_linux.sh      # One-command Linux executable builder
├── SnakeGame.spec      # PyInstaller build configuration
├── main.py             # State, input, game loop, sound, and interface
├── requirements.txt    # Runtime dependency
├── requirements-build.txt
├── CHANGELOG.md
└── VERSION
```

## Troubleshooting

### `ModuleNotFoundError: No module named 'pygame'`

Activate `.venv`, then install the requirement with the same interpreter:

```bash
python -m pip install -r requirements.txt
```

### `pygame-2.6.1.tar.gz` or `sdl2-config` error on Python 3.14

You are using an older dependency file. This final project already uses:

```text
pygame-ce>=2.5.7,<3
```

### Sound is unavailable

The game still works normally. Check that your operating system has an active
audio output device, then restart the game. Press `M` to confirm sound is on.
