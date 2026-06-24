

import pygame.sprite
import pymunk

from Map.collision_types import CollisionTypes


class MapObject(pygame.sprite.Sprite):
    """
    Default map object
    """
    def __init__(self,position, image, w, h,friction = 1):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(topleft=position)

        self.body = pymunk.Body(body_type=pymunk.Body.STATIC)
        self.body.position = (position[0] + w / 2, position[1] + h / 2)
        self.shape = pymunk.Poly.create_box(self.body, (w, h))
        self.shape.friction = friction
        self.shape.sprite = self
        self.shape.collision_type = CollisionTypes.NOTHING.value
