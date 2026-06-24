# Dungeon Crawler

A 2D dungeon-crawler platformer written in Python with `pygame` (rendering/input)
and `pymunk` (physics). Fight your way through cave levels, defeat enemies, collect
coins and spend them at pedestals to grow stronger.

---

## Running in development

The project targets **Python 3.13** and uses [**uv**](https://docs.astral.sh/uv/)
for dependency management.

### 1. Install uv

- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **Linux / macOS:**
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

(See the uv docs for other installation methods.)

### 2. Set up and run

From the project root:

```bash
uv venv     # create the virtual environment (first time only)
uv sync     # install all dependencies from pyproject.toml / uv.lock
uv run python main.py   # launch the game
```

### Running the tests

```bash
uv run pytest
```

Tests cover the level-data validation logic and run without a display.

---

## Building a standalone executable

The game can be packaged into a single self-contained executable with
[PyInstaller](https://pyinstaller.org/) via the bundled build script:

```bash
uv run python build.py            # windowed release  -> dist/DungeonCrawler.exe
uv run python build.py --debug    # same, but keeps a console window for troubleshooting
```

The result is `dist/DungeonCrawler.exe` (no Python installation required to run it).

---

## Controls

Defaults (rebindable in **Settings → Keybinds**; a gamepad is also supported):

| Action | Key |
| --- | --- |
| Move left / right | `A` / `D` |
| Look up / down | `W` / `S` |
| Jump | `Space` |
| Attack | `Q` |
| Interact (pedestals, switches) | `E` |
| Next / previous weapon | `R` / `F` |
| Pause | `Esc` |

---

## Gameplay

- **Three weapons**, switched on the fly: **sword** (melee), **bow** (arrows) and
  **wand** (magic orbs).
- **Enemies** — slime, zombie, skeleton and wizard — with line-of-sight aware AI:
  they only chase/attack when there is a clear line to the player (no wall in between).
- **Pedestals** let you trade coins for permanent upgrades: a **heart** pedestal
  raises max health, a **sword** pedestal raises the damage multiplier.
- **Coins and potions** drop from defeated enemies; coins buy upgrades, potions heal.
- **Level switches** carry the player between levels.
- **Saving** — four save slots; progress (level and player stats) persists to disk.
- **Settings** — resolution, fullscreen, music/SFX volume and full key remapping.

---

## Project structure

```
main.py            Entry point — creates and starts the Game
paths.py           resource_path / user_data_path (dev + PyInstaller bundle)
build.py           PyInstaller build script

Game/              Game loop, state machine and physics wiring
  game.py            Main loop, game states, level loading, saving
  collision_handler.py   pymunk collision callbacks (damage, pickups, switches)

Map/               Everything that lives in the world
  Entities/          Player, enemies (slime/zombie/skeleton/wizard), coins, potions
  Objects/           Terrain, decorations, interactables (pedestals), level switches
  Projectiles/       Arrow, magic orb, melee hitbox
  Weapons/           Weapon definitions and projectile spawning
  Textures/          Sprites and images

Levels/            Level loading and data
  level.py           Loads a level: validates JSON, then builds the world
  Levels_Data/       Level JSON files + schema.py (pydantic validation schema)
  Saved/             Save files (user data)

Rendering/         renderer.py (draw pipeline) and camera.py (smooth follow camera)
Menus/             Main, pause, settings, keybind, save-selector and death menus
Settings/          Settings + keymap, loaded/saved as JSON
Sounds/            SoundManager + audio assets (SFX and music)
tests/             pytest unit tests
```

