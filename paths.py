"""Filesystem paths that work both in development and in a PyInstaller bundle.

PyInstaller ``--onefile`` unpacks bundled (read-only) assets into a temporary
directory exposed as ``sys._MEIPASS``; writable data must NOT live there.

- Read bundled assets (textures, level JSON, fonts) via ``resource_path``.
- Read/write user data (settings, save files) via ``user_data_path``.

In development (not frozen) both resolve relative to the project root, so the
on-disk layout is unchanged.
"""

import sys
from pathlib import Path


def _bundle_dir() -> Path:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    return Path(__file__).resolve().parent


def resource_path(rel: str) -> str:
    """Absolute path to a bundled, read-only asset."""
    return str(_bundle_dir() / rel)


def user_data_path(rel: str) -> str:
    """Absolute path to writable user data; creates the parent directory.

    Frozen: next to the executable. Development: in the project tree.
    """
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent
    full = base / rel
    full.parent.mkdir(parents=True, exist_ok=True)
    return str(full)
