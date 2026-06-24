import os
import random
import re

import pymunk
import pygame


from Map.Entities import entity
from Map.Entities.coin import Coin
from Map.Entities.direction import Direction
from Map.Entities.potion import Potion
from Map.Projectiles.melee import Melee
from Map.collision_types import CollisionTypes



class Enemy(entity.Entity):
    """
    Generic class for all enemies. Contains basic AI, taking damage, and dying support
    """
    def __init__(self, position, image_path, mass,friction, size, game, health, damage, jump_speed, movement_speed, num_to_drop):
        super().__init__(position, 'Map/Textures/enemies/' +image_path, mass,friction,size, game)

        self.sight_range = 0
        self.attack_range = 0
        self.to_next_attack = 0
        self.health_max = health
        self.health = health
        self.damage = damage
        self.jump_speed = jump_speed
        self.movement_speed = movement_speed
        self.direction = Direction.RIGHT
        self.num_to_drop = num_to_drop

        self.shape.collision_type = CollisionTypes.ENEMY.value
        #set filters to skip collision with other enemies and collectables
        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.ENEMY.value,
            mask = pymunk.ShapeFilter.ALL_MASKS() ^ (CollisionTypes.ENEMY.value + CollisionTypes.COLLECTABLE.value)
        )




    def take_damage(self, amount):
        """
        Take specified amount of damage
        :param amount:
        :return:
        """
        self.health -= amount
        self.flash_damage()
        if self.health <= 0:
            self.die()

    def die(self):
        """
        Performed if health <= 0
        Spawns coins/potions accordingly to number of spawns with chances:
        80 % chance for coins
            of which 60% for bronze, 30% for silver and 10% for gold
        20% chance for potion
            of which 80% for small and 20% for big
        Than removes itself
        :return:
        """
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
        if self in self.game.enemies:
            self.game.enemies.remove(self)
            for projectile in self.game.projectiles:
                if isinstance(projectile, Melee) and projectile.owner == self:
                    projectile.destroy()


    def attack(self, game):

        pass


    def basic_ai(self, game):
        """
        If enemy is not attacking and is in range (sight or attack) and has line of sight performs specified action
        :param game:
        :return:
        """
        range_to_player = game.check_distance_to_player(self)


        if not self.is_attacking:
            self.to_next_attack = max(0, self.to_next_attack - game.dt)

            if self.body.position.x > game.player.body.position.x:
                self.direction = Direction.LEFT
            else:
                self.direction = Direction.RIGHT

        if self.is_attacking:
            self._advance_attack(game)

        elif range_to_player < self.attack_range :
            if self.to_next_attack == 0 and game.has_line_of_sight(self):
                self.attack(game)

        elif range_to_player < self.sight_range and game.has_line_of_sight(self):

            if self.body.position.x > game.player.body.position.x:
                self.body.velocity = (-self.movement_speed, self.body.velocity.y)
            else:
                self.body.velocity = (self.movement_speed, self.body.velocity.y)
        else:
            pass

    def _advance_attack(self,game):
        pass