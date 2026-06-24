import json
import os
from pathlib import Path

from dataclasses import dataclass, field

from Settings.keymap import Keymap
from paths import user_data_path

settings_path = user_data_path('Settings/Saved/settings.json')

@dataclass
class Settings:
    """
    Holds all settings for the game
    """

    fps: int = 60
    is_fullscreen: bool = False
    screen_width: int = 800
    screen_height: int = 600
    music_volume: float = 0.5
    sfx_volume: float = 0.5
    keymap : Keymap = field(default_factory=Keymap)

    def save_settings(self,  filepath: str = settings_path):
        """
        saves current settings in a .json format file
        :param filepath:
        :return:
        """
        try:
            directory = os.path.dirname(filepath)
            if directory:
                Path(directory).mkdir(parents=True, exist_ok=True)

            settings_data = {
                'fps': self.fps,
                'is_fullscreen': self.is_fullscreen,
                'screen_width': self.screen_width,
                'screen_height': self.screen_height,
                'music_volume': self.music_volume,
                'sfx_volume': self.sfx_volume,
                'keymap': self.keymap.to_dict()
            }

            with open(filepath, 'w') as f:
                json.dump(settings_data, f, indent=4)

        except Exception as e:
            print(f"Error saving settings: {e}")


    @staticmethod
    def load_settings(filepath: str = settings_path) -> 'Settings':
        """
        loads settings data from a .json format file, creates and returns Settings object
        :param filepath:
        :return:
        """
        try:
            if not os.path.exists(filepath):
                print(f"Settings file not found at {filepath}, creating new settings with defaults")
                return Settings()

            with open(filepath, 'r') as f:
                settings_data = json.load(f)

            keymap_data = settings_data.get('keymap', {})
            keymap = Keymap.from_dict(keymap_data)

            settings = Settings(
                fps=settings_data.get('fps', 60),
                is_fullscreen=settings_data.get('is_fullscreen', False),
                screen_width=settings_data.get('screen_width', 800),
                screen_height=settings_data.get('screen_height', 600),
                music_volume=settings_data.get('music_volume', 0.5),
                sfx_volume=settings_data.get('sfx_volume', 0.5),
                keymap=keymap
            )

            return settings
        except Exception as e:
            print(f"Error loading settings: {e}, using default settings")
            return Settings()