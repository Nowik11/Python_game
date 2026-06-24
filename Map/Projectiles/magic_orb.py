import pymunk

from Map.Projectiles.projectile import Projectile


def no_gravity(body, gravity, damping, dt):
    """
    Function that ovverides default gravity function for orb to not have gravity
    :param body:
    :param gravity:
    :param damping:
    :param dt:
    :return:
    """
    pymunk.Body.update_velocity(body, (0, 0), damping, dt)

class MagicOrb(Projectile):
    """
    Magic orb projectile with collisions and no gravity
    """
    def __init__(self, game, position, velocity, damage, owner=None):
        super().__init__(game, position, velocity, "magic_orb.png", (9, 9), damage, owner)

        self.body.velocity_func = no_gravity



