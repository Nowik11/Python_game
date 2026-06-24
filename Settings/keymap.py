from dataclasses import dataclass, fields
import pygame

@dataclass
class Keymap:
    """
    Holds keybind data for the game, each possible player action is assigned a respective keyboard key code
    """

    move_left: int = pygame.K_a
    move_right: int = pygame.K_d
    look_up: int = pygame.K_w
    look_down: int = pygame.K_s
    jump: int = pygame.K_SPACE
    attack: int = pygame.K_q
    interact: int = pygame.K_e
    inventory: int = pygame.K_i
    change_weapon_slot_up: int = pygame.K_r
    change_weapon_slot_down: int = pygame.K_f

    @staticmethod
    def action_names():
        """
        returns list of all possible actions
        :return:
        """
        return [f.name for f in fields(Keymap)]

    def get_key(self, action: str) -> int:
        """
        returns key code for the given action
        :param action:
        :return:
        """
        return getattr(self, action)

    def set_key(self, action: str, key_code: int) -> None:
        """
        sets key code for the given action
        :param action:
        :param key_code:
        :return:
        """
        setattr(self, action, key_code)

    def find_action_for_key(self, key_code: int, exclude: str | None = None) -> str | None:
        """
        checks if there exists an action with the given key code assigned
        can ignore one given action in order to search for conflicts
        :param key_code:
        :param exclude:
        :return:
        """
        for action in self.action_names():
            if action == exclude:
                continue
            if self.get_key(action) == key_code:
                return action
        return None

    def to_dict(self) -> dict:
        """
        returns a dictionary representation of the keymap for easy saving
        :return:
        """
        return {action: pygame.key.name(getattr(self, action)) for action in self.action_names()}

    @staticmethod
    def from_dict(data: dict) -> "Keymap":
        """
        recreates keymap from a dictionary for easy loading
        :param data:
        :return:
        """
        keymap = Keymap()
        for action, key_name in data.items():
            if action in Keymap.action_names():
                try:
                    keymap.set_key(action, pygame.key.key_code(key_name))
                except ValueError:
                    pass
        return keymap