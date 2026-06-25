"""Unit tests for loading and handling saved settings."""

import json
from pathlib import Path
import tempfile

from Settings.settings import Settings



def test_load_nonexistent_file_returns_default():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "no_such_settings.json"
        assert not p.exists()

        s = Settings.load_settings(str(p))
        default = Settings()

        assert s.fps == default.fps
        assert s.screen_width == default.screen_width
        assert s.music_volume == default.music_volume

        assert s.keymap.get_key("move_left") == default.keymap.get_key("move_left")


def test_load_valid_file_parses_values():
    # Create a valid settings JSON and ensure it is parsed into a Settings object
    payload = {
        "fps": 30,
        "is_fullscreen": True,
        "screen_width": 1024,
        "screen_height": 768,
        "music_volume": 0.2,
        "sfx_volume": 0.1,
        # omit keymap to ensure defaults are used when keymap is absent
    }

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "settings.json"
        p.write_text(json.dumps(payload), encoding="utf-8")

        s = Settings.load_settings(str(p))

        assert s.fps == 30
        assert s.is_fullscreen is True
        assert s.screen_width == 1024
        assert s.screen_height == 768
        assert abs(s.music_volume - 0.2) < 1e-6
        assert abs(s.sfx_volume - 0.1) < 1e-6


def test_load_malformed_json_returns_default():

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.json"
        p.write_text("{not: valid json,,,}", encoding="utf-8")

        s = Settings.load_settings(str(p))
        default = Settings()
        assert s.fps == default.fps
        assert s.screen_width == default.screen_width


