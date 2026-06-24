import math
from enum import Enum

from Map.Projectiles.arrow import Arrow
from Map.Projectiles.magic_orb import MagicOrb
from Map.Projectiles.melee import Melee


class ProjectileEmitted(Enum):
    MELEE = 1
    ARROW = 2
    MAGIC_ORB = 3

def scale_velocity(velocity, speed):
    """helper function to scale the velocity according to the speed of the projectile spawned"""
    length = math.hypot(velocity[0], velocity[1])
    return velocity[0] / length * speed, velocity[1] / length * speed

class Weapon:
    """
    Class representing a weapon used by player
    """
    def __init__(self,name,image,projectile : ProjectileEmitted, damage, game, cooldown, spawn_speed =0 ):
        self.projectile : ProjectileEmitted = projectile
        self.damage = damage
        self.game = game
        self.spawn_speed = spawn_speed
        self.name = name
        self.cooldown = cooldown


    def spawn_projectile(self, position, damage_mult, velocity, facing, owner=None):
        """
        spawns a projectile depending on weapon type
        :param position:
        :param damage_mult:
        :param velocity:
        :param facing:
        :param owner:
        :return:
        """

        if self.projectile == ProjectileEmitted.MELEE:

            return Melee(self.game, (position[0] + facing*25,position[1]), self.damage*damage_mult, (25,32),0.2, owner)
        elif self.projectile == ProjectileEmitted.ARROW:
            return Arrow(self.game, (position[0] + facing*16,position[1]), scale_velocity((velocity[0],velocity[1] - 0.2),self.spawn_speed), self.damage*damage_mult, owner)
        elif self.projectile == ProjectileEmitted.MAGIC_ORB:
            return MagicOrb(self.game, (position[0] + facing*9,position[1]),scale_velocity(velocity, self.spawn_speed) , self.damage*damage_mult, owner)
        else:
            raise NotImplementedError