from enum import Enum

import pygame.sprite

class TileType(Enum):
    GRASS = "grass.png"

class MapTile(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_type : TileType):
        super().__init__()
        try:
            self.image = pygame.image.load("Map/Textures/" + tile_type.value).convert_alpha()
        except pygame.error as e:
            print(f"Error loading tile image: {e}")
            self.image = pygame.Surface((32, 32))
            # temporary size od tile needs to be decided, probably better to organize single tiles into bigger objects
            # to render less objects

        self.rect = self.image.get_rect(topleft=(x,y))

