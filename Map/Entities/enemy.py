import os
import random
import re

import pymunk
import pygame


from Map.Entities import entity
from Map.Entities.coin import Coin
from Map.Entities.direction import Direction
from Map.Entities.potion import Potion
from Map.collision_types import CollisionTypes



class Enemy(entity.Entity):
    def __init__(self, position, image_path, mass,friction, size, game, health, damage, jump_speed, movement_speed, num_to_drop):
        super().__init__(position, 'Map/Textures/enemies/' +image_path, mass,friction,size, game)

        self.health_max = health
        self.health = health
        self.damage = damage
        self.jump_speed = jump_speed
        self.movement_speed = movement_speed
        self.direction = Direction.RIGHT
        self.num_to_drop = num_to_drop

        self.shape.collision_type = CollisionTypes.ENEMY.value
        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.ENEMY.value,
            mask = pymunk.ShapeFilter.ALL_MASKS() ^ (CollisionTypes.ENEMY.value + CollisionTypes.COLLECTABLE.value)
        )




    def take_damage(self, amount):
        self.health -= amount
        self.flash_damage()
        if self.health <= 0:
            self.die()

    def die(self):
        for _ in range(self.num_to_drop):
            rng = random.random()
            if rng <= 0.8 :
                rng2 = random.random()
                if rng2 <= 0.6:
                    value = 1
                elif rng2 <= 0.9:
                    value = 5
                else:
                    value = 10
                self.game.add_collectable(Coin(self.body.position, value, self.game))
            else:
                rng2 = random.random()
                if rng2 <= 0.8:
                    self.game.add_collectable(Potion(self.body.position, 0, self.game))
                else:
                    self.game.add_collectable(Potion(self.body.position, 1, self.game))
        self.game.space.remove(self.shape)
        self.game.enemies.remove(self)

    def attack(self, game):
        pass



