import pymunk
from pymunk import ShapeFilter

from Map.Projectiles.projectile import Projectile
from Map.collision_types import CollisionTypes


def no_gravity(body, gravity, damping, dt):
    """
    No gravity function
    :param body:
    :param gravity:
    :param damping:
    :param dt:
    :return:
    """
    pymunk.Body.update_velocity(body, (0, 0), damping, dt)

class Melee(Projectile):
    """
    Melee unmovable projectile, used to unify damage from attacks
    """
    def __init__(self, game, position, damage,size,lifetime, owner=None):
        super().__init__(game, position, (0,0), "empty.png", size, damage, owner)

        self.body.velocity_func = no_gravity

        self.shape.filter = pymunk.ShapeFilter(
            categories=CollisionTypes.PROJECTILE.value,
            mask=ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.PROJECTILE.value + CollisionTypes.TILE.value)
        )
        self.lifetime = lifetime
        self.lived = lifetime

    def update(self,game):
        """
        Update the melee projectile, and decrease its lifetime
        :param game:
        :return:
        """

        lived = self.lived - game.dt

        if lived < 0:
            self.destroy()
