import random
from typing import Tuple

import pygame
from enum import Enum

from Map.Objects.Interactables.interactable import Interactable
from paths import resource_path

class PedestalType(Enum):
    EXTRA_HEALTH = 1
    DAMAGE_INCREASE = 2

class Pedestal(Interactable):
    """
    Class implementing pedestal, interactable object providing boost of statistics for coins
    NOTE : coin range returns values from [ a, b )
    """

    def __init__(self, position, texture_path, w, h, space, cost_range : Tuple[int, int], type_ , boost_value):
        super().__init__(position, texture_path, w, h, space)

        self.cost = int(random.uniform(cost_range[0], cost_range[1]))
        self.type = type_
        self.boost_value = boost_value
        try:
            self.inactive_image = pygame.image.load(resource_path("Map/Textures/pedestals/pedestal_empty.png"))
        except pygame.error as e:
            print(f"Couldn't load empty pedestal : {e}")
            self.inactive_image = pygame.surface.Surface((w, h))
            self.inactive_image.fill((255, 0, 255))


    def interact(self, game):
        """
        Check if a pedestal is active, check if player can pay, than provide boost based on type
        :param game:
        :return:
        """
        if not self.active:
            return

        if not game.player.pay(self.cost):
            return

        if self.type == PedestalType.EXTRA_HEALTH:
            game.player.increase_max_health(self.boost_value)

        elif self.type == PedestalType.DAMAGE_INCREASE:
            game.player.increase_dmg_mult(self.boost_value)
        else:

            raise NotImplementedError

        self.image = self.inactive_image
        self.active = False


