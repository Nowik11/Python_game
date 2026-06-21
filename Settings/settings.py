from dataclasses import dataclass, field

from Settings.keymap import Keymap


@dataclass
class Settings:

    fps = 60
    is_fullscreen: bool = False
    screen_width: int = 800
    screen_height: int = 600
    keymap : Keymap = field(default_factory=Keymap)
