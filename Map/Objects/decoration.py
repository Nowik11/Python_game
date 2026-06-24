
from Map.Objects.map_object import MapObject


class Decoration(MapObject):
    """
    Simple object to draw decorations
    """
    def __init__(self, position, texture_path, w, h):
        super().__init__(position, texture_path, w, h, 0)

        self.shape = None
        self.body = None
