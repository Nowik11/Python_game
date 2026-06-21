import random

import pygame
import pymunk
from pymunk import ShapeFilter

from Map.Entities import entity
from Map.Entities.player import Player
from Map.collision_types import CollisionTypes


class Coin(entity.Entity):
    def __init__(self, position, value ,game):
        if value == 1:
            image_path = "Map/Textures/coins/coin_bronze.png"
        elif value == 5:
            image_path = "Map/Textures/coins/coin_silver.png"
        elif value == 10:
            image_path = "Map/Textures/coins/coin_gold.png"
        else :
            raise ValueError("Invalid Coin value")
        super().__init__(position, image_path,0.1, 0.5, (8, 8), game)
        self.value = value
        self.game = game
        self.shape.collision_type = CollisionTypes.COLLECTABLE.value
        self.shape.collision_radius = 2
        self.shape.elasticity = 0.4
        self.body.velocity = (random.randint(-200, 200), random.randint(-400, -200))

        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.COLLECTABLE.value,
            mask = ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.ENEMY.value)
        )



    def collect(self):
        self.game.player.collect_coin(self.value)
        self.game.space.remove(self.shape)
        self.game.collectables.remove(self)

