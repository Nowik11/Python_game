import pymunk

from Map.Objects.map_object import MapObject
from Map.collision_types import CollisionTypes


class Interactable(MapObject):
    """
    Generic class for interactable objects
    """
    def __init__(self, position, image, w, h, space, friction=1):
        super().__init__(position, image, w, h, friction)


        self.shape.collision_type = CollisionTypes.INTERACTABLE.value
        # set filters to ignore most collisions
        self.shape.filter = pymunk.ShapeFilter(
            categories=CollisionTypes.INTERACTABLE.value,
            mask = pymunk.ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.PROJECTILE.value + CollisionTypes.ENEMY.value)
        )
        space.add(self.body, self.shape)
        self.active = True

    def interact(self, game):
        """
        Interact with the object
        :param game:
        :return:
        """
        pass