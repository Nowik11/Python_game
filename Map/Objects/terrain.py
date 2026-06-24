from Map.Objects.map_object import MapObject


from Map.collision_types import CollisionTypes


class Terrain(MapObject):
    """
    Terrain object with collisions
    """
    def __init__(self, position, texture_path, w, h, space, friction=1):
        super().__init__(position, texture_path, w, h, friction)
        self.shape.collision_type = CollisionTypes.TILE.value

        space.add(self.body, self.shape)
        self.shape.elasticity = 1
