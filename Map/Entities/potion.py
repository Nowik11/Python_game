import random

import pygame
import pymunk
from pymunk import ShapeFilter

from Map.Entities import entity
from Map.collision_types import CollisionTypes


class Potion(entity.Entity):
    """
    Collectable entity able to heal player
    currently supported potion types :
    0 -> small health potion
    1 -> large health potion
    """
    def __init__(self, position, potion_type, game ):
        if potion_type == 0:
            image_path = "Map/Textures/potions/potion_health_small.png"
            self.collect = self.small_heal
            self.size = (8,8)
        elif potion_type == 1:
            image_path = "Map/Textures/potions/potion_health_large.png"
            self.collect = self.large_heal
            self.size = (12,12)
        else:
            raise ValueError("potion type not supported")

        super().__init__(position, image_path,0.1, 0.5, self.size, game)


        self.shape.collision_type = CollisionTypes.COLLECTABLE.value
        self.shape.collision_radius = 2
        self.shape.elasticity = 0.2

        self.body.velocity = (random.randint(-200, 200), random.randint(-400, -200))

        # turn off collisions with collectables and enemies
        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.COLLECTABLE.value,
            mask = ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.ENEMY.value)
        )



    def small_heal(self, player,space,collectables):
        """"
        Heals player by 25 and removes itself
        :param player:
        :param space:
        :param collectables:
        :return:
        """
        player.heal(25)
        space.remove(self.shape)
        collectables.remove(self)

    def large_heal(self, player,space,collectables):
        """
        Heals player tu full and removes itself
        :param player:
        :param space:
        :param collectables:
        :return:
        """
        player.full_heal()
        space.remove(self.shape)
        collectables.remove(self)