"""Tests for saving settings and game/world state."""

import json
from pathlib import Path
import tempfile
from types import SimpleNamespace

from Settings.settings import Settings
from Game.game import Game


def test_save_settings_writes_json_with_keymap():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "settings_out.json"

        s = Settings()

        s.keymap.to_dict = lambda: {"move_left": "a", "move_right": "d"}

        s.fps = 42
        s.screen_width = 1280
        s.music_volume = 0.33

        s.save_settings(str(p))

        assert p.exists()
        data = json.loads(p.read_text(encoding="utf-8"))

        assert data["fps"] == 42
        assert data["screen_width"] == 1280
        assert abs(data["music_volume"] - 0.33) < 1e-6
        assert data["keymap"] == {"move_left": "a", "move_right": "d"}


def test_save_game_writes_level_and_player_data():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "savegame.json"

        g = Game()
        # Prepare minimal level and player that match what save_game expects
        g.level = SimpleNamespace(name="test_level")
        class DummyPlayer:
            def to_dict(self):
                return {"position": (10.0, 20.0), "health": 77, "coinage": 5}

        g.player = DummyPlayer()
        g.save_file_path = str(p)

        g.save_game()

        assert p.exists()
        data = json.loads(p.read_text(encoding="utf-8"))

        assert data["level_name"] == "test_level"
        assert data["player_data"]["health"] == 77
        assert tuple(data["player_data"]["position"]) == (10.0, 20.0)

