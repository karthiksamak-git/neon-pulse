<picture><img src=".github/cover.svg" width="100%" alt="Neon Pulse"></picture>

**Neon Pulse** is a desktop arcade shooter built with Python and Pygame. Move independently of your aim, clear incoming enemies and keep space around the ship as the spawn interval shortens.

## Run locally

Use a Python environment with a graphical desktop.

```sh
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell.

```sh
python -m pip install pygame
python main.py
```

## Controls

| Action | Input |
| --- | --- |
| Move | **W A S D** or arrow keys |
| Aim | Move the mouse |
| Fire | Hold **Space** |
| End the round | **Esc** |
| Play again | Press and release a key at the game-over screen |
| Quit | Close the window |

## Scoring and difficulty

Each destroyed enemy adds **10 points**. The spawn interval starts at two seconds and decreases with the score until it reaches half a second. A new round resets the score.

## Code guide

- [main.py](main.py) coordinates the game loop, collisions, score and restart screen.
- [sprites.py](sprites.py) implements the player, enemies, shots, particles and background stars.
- [settings.py](settings.py) sets the 1280 × 720 window, 60 FPS target, movement speeds and firing cooldown.

After changing a speed or cooldown, check movement in all four directions, aim while moving, hold Space for several shots and restart after a collision.
