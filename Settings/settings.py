import json
import pygame
import os
from pathlib import Path

from dataclasses import dataclass, field

from Settings.keymap import Keymap

# Mapping from pygame key constants to readable names
PYGAME_KEY_NAMES = {v: k for k, v in pygame.__dict__.items() if k.startswith('K_')}

# Reverse mapping to get pygame constants from names
KEY_NAMES_TO_PYGAME = {v: k for k, v in PYGAME_KEY_NAMES.items()}

def _convert_keymap_to_dict(keymap: Keymap) -> dict:
    return {
        'move_left': PYGAME_KEY_NAMES.get(keymap.move_left, keymap.move_left),
        'move_right': PYGAME_KEY_NAMES.get(keymap.move_right, keymap.move_right),
        'look_up': PYGAME_KEY_NAMES.get(keymap.look_up, keymap.look_up),
        'look_down': PYGAME_KEY_NAMES.get(keymap.look_down, keymap.look_down),
        'jump': PYGAME_KEY_NAMES.get(keymap.jump, keymap.jump),
        'attack': PYGAME_KEY_NAMES.get(keymap.attack, keymap.attack),
        'interact': PYGAME_KEY_NAMES.get(keymap.interact, keymap.interact),
        'escape': PYGAME_KEY_NAMES.get(keymap.escape, keymap.escape),
        'inventory': PYGAME_KEY_NAMES.get(keymap.inventory, keymap.inventory),
        'change_weapon_slot_up': PYGAME_KEY_NAMES.get(keymap.change_weapon_slot_up, keymap.change_weapon_slot_up),
        'change_weapon_slot_down': PYGAME_KEY_NAMES.get(keymap.change_weapon_slot_down, keymap.change_weapon_slot_down),
    }


def _convert_dict_to_keymap(keymap_dict: dict) -> Keymap:
    keymap = Keymap()

    for key, value in keymap_dict.items():
        # If value is a string, convert it to pygame constant; otherwise use as-is
        if isinstance(value, str):
            pygame_key = getattr(pygame, value, None)
            if pygame_key is not None:
                setattr(keymap, key, pygame_key)
        else:
            setattr(keymap, key, value)

    return keymap

@dataclass
class Settings:

    fps: int = 60
    is_fullscreen: bool = False
    screen_width: int = 800
    screen_height: int = 600
    keymap : Keymap = field(default_factory=Keymap)

    def save_settings(self,  filepath: str = 'Settings/Saved/settings.json'):
        try:
            # Ensure the directory exists
            directory = os.path.dirname(filepath)
            if directory:
                Path(directory).mkdir(parents=True, exist_ok=True)

            # Prepare data for JSON serialization
            settings_data = {
                'fps': self.fps,
                'is_fullscreen': self.is_fullscreen,
                'screen_width': self.screen_width,
                'screen_height': self.screen_height,
                'keymap': _convert_keymap_to_dict(self.keymap)
            }

            # Write to JSON file
            with open(filepath, 'w') as f:
                json.dump(settings_data, f, indent=4)

        except Exception as e:
            print(f"Error saving settings: {e}")


    @staticmethod
    def load_settings(filepath: str = 'Settings/Saved/settings.json') -> 'Settings':
        try:
            if not os.path.exists(filepath):
                print(f"Settings file not found at {filepath}, creating new settings with defaults")
                return Settings()

            with open(filepath, 'r') as f:
                settings_data = json.load(f)

            # Create a new Keymap from the loaded data
            keymap_data = settings_data.get('keymap', {})
            keymap = _convert_dict_to_keymap(keymap_data)

            # Create and return Settings object
            settings = Settings(
                fps=settings_data.get('fps', 60),
                is_fullscreen=settings_data.get('is_fullscreen', False),
                screen_width=settings_data.get('screen_width', 800),
                screen_height=settings_data.get('screen_height', 600),
                keymap=keymap
            )

            return settings
        except Exception as e:
            print(f"Error loading settings: {e}, using default settings")
            return Settings()