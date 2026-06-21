import json

import pygame

from Map.Entities.Enemies.slime import Slime
from Map.Objects.terrain import Terrain
from Map.Textures.texture_maps import TextureMap


class Level:
    def __init__(self, name, game):
        self.name = name
        self.game = game

        self.size = (0, 0)
        self.terrain = []
        self.decorations = []
        self.enemies = []
        self.block_size = 32
        self.parse_level()

    def parse_level(self):
        with open(f'Levels/Levels_Data/{self.name}.json') as json_file:
            data = json.load(json_file)

            self.size = (data["width"], data["height"])
            self.block_size = data["block_size"]

            terrain = data["terrain"]
            for terrain_type in terrain:
                try:
                    path = TextureMap.terrain[terrain_type["type"]]
                    image = pygame.image.load("Map/Textures/" + path).convert_alpha()
                except pygame.error as e:
                    print(f"Error loading tile image: {e}")
                    image = pygame.Surface((32, 32))
                    image.fill((255, 0, 255))

                for position in terrain_type["positions"]:
                    self.terrain.append(Terrain((position[0] * self.block_size, position[1] * self.block_size), image, self.block_size, self.block_size, self.game.space))

            enemies = data["enemies"]
            for enemy in enemies:
                enemy_type = enemy["type"]
                if enemy_type == "slime":

                    parameters= enemy["parameters"]
                    for parameter in parameters:
                        self.game.enemies.append(Slime(
                            (parameter["position"][0]*self.block_size, parameter["position"][1]*self.block_size),
                            (parameter["move_borders"][0]*self.block_size, parameter["move_borders"][1]*self.block_size),
                            self.game
                        ))
                else:
                    raise NotImplementedError








