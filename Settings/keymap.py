from dataclasses import dataclass, fields, asdict
import pygame

@dataclass
class Keymap:

    move_left: int = pygame.K_a
    move_right: int = pygame.K_d
    look_up: int = pygame.K_w
    look_down: int = pygame.K_s
    jump: int = pygame.K_SPACE
    attack: int = pygame.K_q
    interact: int = pygame.K_e
    escape: int = pygame.K_ESCAPE
    inventory: int = pygame.K_i
    change_weapon_slot_up: int = pygame.K_r
    change_weapon_slot_down: int = pygame.K_f

    @classmethod
    def action_names(cls):
        """Names of every rebindable action, in declaration order."""
        return [f.name for f in fields(cls)]

    def get_key(self, action: str) -> int:
        return getattr(self, action)

    def set_key(self, action: str, key_code: int) -> None:
        setattr(self, action, key_code)

    def find_action_for_key(self, key_code: int, exclude: str | None = None) -> str | None:
        """Return the action currently bound to key_code, if any (used to flag conflicts)."""
        for action in self.action_names():
            if action == exclude:
                continue
            if self.get_key(action) == key_code:
                return action
        return None

    def to_dict(self) -> dict:
        return {action: pygame.key.name(getattr(self, action)) for action in self.action_names()}

    @classmethod
    def from_dict(cls, data: dict) -> "Keymap":
        keymap = cls()
        for action, key_name in data.items():
            if action in cls.action_names():
                try:
                    keymap.set_key(action, pygame.key.key_code(key_name))
                except ValueError:
                    pass  # unknown key name in save file; keep the default
        return keymap