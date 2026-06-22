import pymunk

from Map.Objects.map_object import MapObject
from Map.collision_types import CollisionTypes


class Interactable(MapObject):
    def __init__(self, position, texture_path, w, h, space, friction=1):
        super().__init__(position, texture_path, w, h, friction)
        self.shape.collision_type = CollisionTypes.INTERACTABLE.value
        self.shape.filter = pymunk.ShapeFilter(
            categories=CollisionTypes.INTERACTABLE.value,
            mask = pymunk.ShapeFilter.ALL_MASKS() ^ (CollisionTypes.COLLECTABLE.value + CollisionTypes.PROJECTILE.value + CollisionTypes.ENEMY.value)
        )
        space.add(self.body, self.shape)


    def interact(self, game):
        pass