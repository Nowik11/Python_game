import json
import re

import pygame

from Map.Entities.Enemies.skeleton import Skeleton
from Map.Entities.Enemies.slime import Slime
from Map.Entities.Enemies.wizard import Wizard
from Map.Entities.Enemies.zombie import Zombie
from Map.Objects.Interactables.pedestal import Pedestal, PedestalType
from Map.Objects.decoration import Decoration
from Map.Objects.level_switch import LevelSwitch
from Map.Objects.terrain import Terrain
from Map.Textures.texture_maps import TextureMap


class Level:
    def __init__(self, name, game):
        self.name = name
        self.game = game

        self.size = (0, 0)
        self.size_px = (0,0)
        self.terrain = []
        self.decorations = []
        self.interactables = []
        self.enemies = []
        self.level_switches = []
        self.block_size = 32
        self.parse_level()


    def parse_level(self):
        with open(f'Levels/Levels_Data/{self.name}.json') as json_file:
            data = json.load(json_file)

            self.size = (data["width"], data["height"])
            self.block_size = data["block_size"]
            self.size_px = (self.size[0] * self.block_size, self.size[1]* self.block_size)
            if "terrain" in data:
                terrain = data["terrain"]
                for terrain_type in terrain:
                    try:
                        path = TextureMap.terrain[terrain_type["type"]]
                        image = pygame.image.load("Map/Textures/" + path).convert_alpha()
                    except pygame.error as e:
                        print(f"Error loading tile image: {e}")
                        image = pygame.Surface((self.block_size, self.block_size))
                        image.fill((255, 0, 255))

                    for position in terrain_type["positions"]:
                        self.terrain.append(Terrain((position[0] * self.block_size, position[1] * self.block_size), image, self.block_size, self.block_size, self.game.space))

            if "enemies" in data:

                enemies = data["enemies"]
                for enemy in enemies:
                    enemy_type = enemy["type"]
                    if enemy_type == "slime":

                        parameters= enemy["parameters"]
                        for parameter in parameters:
                            slime = Slime(
                                (parameter["position"][0]*self.block_size, parameter["position"][1]*self.block_size),
                                (parameter["move_borders"][0]*self.block_size, parameter["move_borders"][1]*self.block_size),
                                self.game)
                            self.enemies.append(slime)
                            self.game.add_enemy(slime)
                    elif enemy_type == "wizard" :

                        positions = enemy["positions"]
                        for position in positions:
                            wizard = Wizard(
                                (position[0]*self.block_size, position[1]*self.block_size),
                                self.game
                            )
                            self.enemies.append(wizard)
                            self.game.add_enemy(wizard)
                    elif enemy_type == "skeleton":

                        positions = enemy["positions"]
                        for position in positions:
                            skeleton = Skeleton(
                                (position[0] * self.block_size, position[1] * self.block_size),
                                self.game
                            )
                            self.enemies.append(skeleton)
                            self.game.add_enemy(skeleton)
                    elif enemy_type == "zombie":

                        positions = enemy["positions"]
                        for position in positions:
                            zombie = Zombie(
                                (position[0] * self.block_size, position[1] * self.block_size),
                                self.game
                            )
                            self.enemies.append(zombie)
                            self.game.add_enemy(zombie)

                    else:
                        raise NotImplementedError

            if "decorations" in data:
                decorations = data["decorations"]
                for decoration in decorations:

                    path = TextureMap.decorations[decoration["type"]]

                    try:
                        image = pygame.image.load("Map/Textures/" + path).convert_alpha()
                    except pygame.error as e:
                        print(f"Error loading tile image: {e}")
                        image = pygame.Surface((self.block_size, self.block_size))
                        image.fill((255, 0, 255))

                    for position in decoration["positions"]:
                        self.decorations.append(Decoration((position[0] * self.block_size, position[1] * self.block_size), image, self.block_size, self.block_size))

            if "interactables" in data:
                interactables = data["interactables"]
                for interactable in interactables:

                    type_ = interactable["type"]
                    subtype = interactable["subtype"]
                    path = TextureMap.interactables[f"{type_}_{subtype}"]


                    try:
                        image = pygame.image.load("Map/Textures/" + path).convert_alpha()

                    except pygame.error as e:
                        print(f"Error loading tile image: {e}")
                        image = pygame.Surface((self.block_size, self.block_size))
                        image.fill((255, 0, 255))


                    for parameter in interactable["parameters"]:
                        if type_ == "pedestal":
                            position = parameter["position"]
                            cost_range = parameter["cost_range"]
                            boost_value = parameter["boost_value"]
                            if subtype == "heart":
                                subtype = PedestalType.EXTRA_HEALTH
                            elif subtype == "sword":
                                subtype = PedestalType.DAMAGE_INCREASE

                            self.interactables.append(
                                Pedestal((position[0]*self.block_size,position[1]*self.block_size), image, self.block_size,self.block_size, self.game.space, cost_range,subtype,boost_value)
                            )
                if "level_switches" in data:
                    level_switches = data["level_switches"]
                    for level_switch in level_switches:
                        position = level_switch["position"]
                        self.level_switches.append(
                            LevelSwitch((position[0]*self.block_size,position[1]*self.block_size),level_switch["destination_lvl"], level_switch["player_pos"],self.game.space,level_switch["is_vertical"], level_switch["reverse"])
                        )






