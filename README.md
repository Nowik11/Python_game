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

Defaults (rebindable in **Settings → Keybinds**; a gamepad is also supported in early access (rebinding is not supported)):

| Action | Key        | Gamepad       |
| --- |------------|---------------|
| Move left / right | `A` / `D` | `X axis`      |
| Look up / down | `W` / `S`  | `Y Axis`      |
| Jump | `Space`    | `A`           |
| Attack | `Q`        | `RT`          |
| Interact | `E`        | `X`           |
| Next / previous weapon | `R` / `F`  | `UP` / `DOWN` |
| Pause | `Esc`      | `MENU`        |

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
- **Saving** — four save slots; progress (level and player stats) persists to disk, saves are made during level transitions.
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
Menus/             Main, credits, pause, settings, keybind, save-selector and death menus
Settings/          Settings + keymap, loaded/saved as JSON
Sounds/            SoundManager + audio assets (SFX and music)
tests/             pytest unit tests
```

---

## Creating levels

Each level is a JSON file at `Levels/Levels_Data/<name>.json`, validated against
`Levels/Levels_Data/schema.py` (a `pydantic` schema) when loaded. A malformed level
fails fast with a clear error instead of crashing mid-load, so the schema is the
source of truth for the format.

### Level JSON format

A level is a grid of `block_size`-pixel tiles. Coordinates are in tiles, origin at the
top-left, with `y` increasing downward.
A simple example can look like this : 
```json
{
  "width": 25, "height": 25, "block_size": 32,
  "terrain":       [ { "type": "stone_top", "positions": [[0, 0], [1, 0]] } ],
  "enemies":       [ { "type": "zombie", "positions": [[5, 10]] },
                     { "type": "slime",  "parameters": [ { "position": [7, 23], "move_borders": [5, 10] } ] } ],
  "decorations":   [ { "type": "mushroom", "positions": [[3, 9]] } ],
  "interactables": [ { "type": "pedestal", "subtype": "heart",
                       "parameters": [ { "position": [5, 19], "cost_range": [25, 40], "boost_value": 25 } ] } ],
  "level_switches":[ { "position": [0, 22], "is_vertical": true,
                       "destination_lvl": "level0", "player_pos": [2, 2], "reverse": false } ]
}

```
A more detailed example is provided in example.json or real levels can be used as reference

- **terrain / decorations** — `type` must be a key in `Map/Textures/texture_maps.py`
  (e.g. `stone_top`, `stone_center`, `platform_mid`, `mushroom`).
- **enemies** — `slime` uses `parameters` (each with a `position` and patrol
  `move_borders`); `zombie` / `skeleton` / `wizard` use a flat `positions` list.
- **interactables** — pedestals; `subtype` is `heart` (raises max HP) or `sword`
  (raises damage). `cost_range` is the coin price range, `boost_value` the upgrade amount.
- **level_switches** — a doorway to another level. `is_vertical` sets orientation,
  `reverse` flips it to the opposite wall, and `destination_lvl` + `player_pos` decide
  where the player arrives. To make a new level reachable, point an existing level's
  `destination_lvl` at it.


