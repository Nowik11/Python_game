import json

import pygame
from pydantic import ValidationError

from Map.Entities.Enemies.skeleton import Skeleton
from Map.Entities.Enemies.slime import Slime
from Map.Entities.Enemies.wizard import Wizard
from Map.Entities.Enemies.zombie import Zombie
from Map.Objects.Interactables.pedestal import Pedestal, PedestalType
from Map.Objects.decoration import Decoration
from Map.Objects.level_switch import LevelSwitch
from Map.Objects.terrain import Terrain
from Map.Textures.texture_maps import TextureMap
from Levels.Levels_Data.schema import LevelSchema, SlimeGroup
from paths import resource_path

POINT_ENEMY_CLASSES = {"wizard": Wizard, "skeleton": Skeleton, "zombie": Zombie}
PEDESTAL_TYPES = {
    "heart": PedestalType.EXTRA_HEALTH,
    "sword": PedestalType.DAMAGE_INCREASE,
}


class Level:
    """
    Main class for storing and loading levels
    """
    def __init__(self, name, game):
        """
        Initializes and loads the level immediately
        :param name: Name of the level
        :param game: Game instance to load to
        """
        self.name = name
        self.game = game

        self.size = (0, 0)
        self.size_px = (0, 0)
        self.terrain = []
        self.decorations = []
        self.interactables = []
        self.enemies = []
        self.level_switches = []
        self.block_size = 32

        self.parse_level()
        self.add_enemies()

    def add_enemies(self):
        """
        Add enemies if loading was successful
        :return:
        """
        for enemy in self.enemies:
            self.game.add_enemy(enemy)

    def load_texture(self, path):
        """
        Loads a texture image from path, if missing replaces with magenta square and logs to console
        :param path:
        :return:
        """

        try:
            return pygame.image.load(resource_path("Map/Textures/" + path)).convert_alpha()
        except pygame.error as e:
            print(f"Error loading tile image '{path}': {e}")
            surface = pygame.Surface((self.block_size, self.block_size))
            surface.fill((255, 0, 255))
            return surface

    def parse_level(self):
        """
        Parses level from file named '<name>.json'. Checks for all potential illegal states and logs to console
        :return:
        """
        path = resource_path(f"Levels/Levels_Data/{self.name}.json")
        try:
            with open(path) as json_file:
                raw = json.load(json_file)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            raise ImportError(f"Cannot read level '{self.name}': {e}") from e

        try:
            data = LevelSchema.model_validate(raw)
        except ValidationError as e:
            raise ImportError(f"Invalid level '{self.name}':\n{e}") from e

        bs = data.block_size
        self.size = (data.width, data.height)
        self.block_size = bs
        self.size_px = (data.width * bs, data.height * bs)

        for group in data.terrain:
            image = self.load_texture(TextureMap.terrain[group.type])
            for x, y in group.positions:
                self.terrain.append(
                    Terrain((x * bs, y * bs), image, bs, bs, self.game.space)
                )

        for group in data.enemies:
            if isinstance(group, SlimeGroup):
                for param in group.parameters:
                    px, py = param.position
                    start, end = param.move_borders
                    self.enemies.append(
                        Slime((px * bs, py * bs), (start * bs, end * bs), self.game)
                    )
            else:
                enemy_cls = POINT_ENEMY_CLASSES[group.type]
                for x, y in group.positions:
                    self.enemies.append(enemy_cls((x * bs, y * bs), self.game))

        for group in data.decorations:
            image = self.load_texture(TextureMap.decorations[group.type])
            for x, y in group.positions:
                self.decorations.append(Decoration((x * bs, y * bs), image, bs, bs))

        for group in data.interactables:
            image = self.load_texture(TextureMap.interactables[f"{group.type}_{group.subtype}"])
            pedestal_type = PEDESTAL_TYPES[group.subtype]
            for param in group.parameters:
                x, y = param.position
                self.interactables.append(
                    Pedestal((x * bs, y * bs), image, bs, bs, self.game.space,
                             tuple(param.cost_range), pedestal_type, param.boost_value)
                )

        for switch in data.level_switches:
            x, y = switch.position
            self.level_switches.append(
                LevelSwitch((x * bs, y * bs), switch.destination_lvl,
                            list(switch.player_pos), self.game.space,
                            switch.is_vertical, switch.reverse)
            )
