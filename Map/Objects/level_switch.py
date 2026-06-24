import pygame
import pymunk

from Map.Objects.map_object import MapObject
from Map.collision_types import CollisionTypes
from paths import resource_path


class LevelSwitch(MapObject):
    """
    Object that allows player to travel between levels
    Contains all data about transition as its parameters
    """
    def __init__(self, position, destination_level, player_spawn_position, space, is_vertical, reverse):

        if is_vertical:
            w = 4
            h = 64
            try :
                image = pygame.image.load(resource_path("Map/Textures/level_switch/level_switch_vertical.png"))
            except pygame.error as e:
                print(f"Couldn't load image for vertical level switch : {e}")
                image = pygame.Surface((32,64))
                image.fill((255,255,255))
            if reverse:
                image = pygame.transform.flip(image, True, False)
        else:
            w = 64
            h = 4
            try :
                image = pygame.image.load(resource_path("Map/Textures/level_switch/level_switch_horizontal.png"))
            except pygame.error as e:

                print(f"Couldn't load image for horizontal level switch : {e}")
                image = pygame.Surface((64,32))
                image.fill((255,255,255))

            image = pygame.transform.scale(image, (64, 32))

            if reverse:
                image = pygame.transform.flip(image, False,  True)

        super().__init__(position,image,w,h)

        self.shape.collision_type = CollisionTypes.LEVEL_SWITCH.value

        self.destination_level = destination_level
        self.player_spawn_position = player_spawn_position
        self.is_vertical = is_vertical

        if reverse and self.is_vertical:
            self.body.position = (self.body.position.x + 28, self.body.position.y)
        if not reverse and not self.is_vertical:
            self.body.position = (self.body.position.x , self.body.position.y + 28)
        space.add(self.body, self.shape)


        self.shape.filter = pymunk.ShapeFilter(
            categories=CollisionTypes.LEVEL_SWITCH.value,

        )

