"""Build a standalone DungeonCrawler executable with PyInstaller.

Usage (from the project root):
    uv run python build.py            # windowed release (no console window)
    uv run python build.py --debug    # keep a console window for troubleshooting

The result is a single file: dist/DungeonCrawler.exe

Read-only assets (textures, level JSON) are bundled with --add-data and located
at runtime via paths.resource_path; user data (settings, saves) is written next
to the executable via paths.user_data_path.
"""

import os
import sys

import PyInstaller.__main__


def main() -> None:
    sep = os.pathsep  # ';' on Windows, ':' elsewhere — separates SOURCE from DEST
    args = [
        "main.py",
        "--name", "DungeonCrawler",
        "--onefile",
        "--noconfirm",
        "--icon", "Map/Textures/icon.ico",
        "--add-data", f"Map/Textures{sep}Map/Textures",
        "--add-data", f"Levels/Levels_Data{sep}Levels/Levels_Data",
        "--add-data", f"Sounds/Sounds_data{sep}Sounds/Sounds_data",
        "--collect-data", "pygame_menu",
    ]
    args.append("--console" if "--debug" in sys.argv else "--windowed")
    PyInstaller.__main__.run(args)


if __name__ == "__main__":
    main()
