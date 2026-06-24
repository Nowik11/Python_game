import pymunk
from pymunk import ShapeFilter

from Map.Entities.direction import Direction
from Map.Entities.entity import Entity
from Map.collision_types import CollisionTypes


class Projectile(Entity):
    """
    Default class to implement projectiles
    """
    def __init__(self, game, position, velocity, image_path, size, damage, owner=None):

        super().__init__(position,f"Map/Textures/projectiles/{image_path}", 1,1,size, game)
        self.owner = owner          # entity that fired it; must not be hit by it
        self.body.velocity = (velocity[0], velocity[1])

        if self.body.velocity.x > 0 :
            self.direction = Direction.RIGHT
        if self.body.velocity.x < 0 :
            self.direction = Direction.LEFT

        self.game = game
        self.shape.elasticity = 0
        self.shape.collision_type = CollisionTypes.PROJECTILE.value

        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.PROJECTILE.value,
            mask = ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.PROJECTILE.value)
        )

        self.damage = damage

    def destroy(self):
        """
        Destroys projectile 
        :return:
        """
        self.game.space.remove(self.shape)
        if self in self.game.projectiles:
            self.game.projectiles.remove(self)



