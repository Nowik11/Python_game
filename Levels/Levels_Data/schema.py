"""
Pydantic schema for level JSON files of levels.
Short example of how the JSON needs to be written provided in example.json
"""

from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field, PositiveInt, field_validator, model_validator

from Map.Textures.texture_maps import TextureMap


Position = tuple[int, int]


class TerrainGroup(BaseModel):
    type: str
    positions: list[Position]

    @field_validator("type")
    @classmethod
    def known_type(cls, v: str) -> str:
        if v not in TextureMap.terrain:
            raise ValueError(f"unknown terrain type '{v}'")
        return v


class DecorationGroup(BaseModel):
    type: str
    positions: list[Position]

    @field_validator("type")
    @classmethod
    def known_type(cls, v: str) -> str:
        if v not in TextureMap.decorations:
            raise ValueError(f"unknown decoration type '{v}'")
        return v


class SlimeParam(BaseModel):
    position: Position
    move_borders: tuple[int, int]


class SlimeGroup(BaseModel):
    type: Literal["slime"]
    parameters: list[SlimeParam]


class PointEnemyGroup(BaseModel):
    type: Literal["wizard", "skeleton", "zombie"]
    positions: list[Position]


EnemyGroup = Annotated[Union[SlimeGroup, PointEnemyGroup], Field(discriminator="type")]


class PedestalParam(BaseModel):
    position: Position
    cost_range: tuple[int, int]
    boost_value: float


class PedestalGroup(BaseModel):
    type: Literal["pedestal"]
    subtype: Literal["heart", "sword"]
    parameters: list[PedestalParam]


class LevelSwitchModel(BaseModel):
    position: Position
    is_vertical: bool
    destination_lvl: str
    player_pos: Position
    reverse: bool


class LevelSchema(BaseModel):
    width: PositiveInt
    height: PositiveInt
    block_size: PositiveInt
    terrain: list[TerrainGroup]
    enemies: list[EnemyGroup] = []
    decorations: list[DecorationGroup] = []
    interactables: list[PedestalGroup] = []
    level_switches: list[LevelSwitchModel] = []

    @field_validator("terrain")
    @classmethod
    def terrain_not_empty(cls, v: list[TerrainGroup]) -> list[TerrainGroup]:
        if not v:
            raise ValueError("can't create level without terrain")
        return v

    @model_validator(mode="after")
    def positions_in_bounds(self) -> "LevelSchema":
        w, h = self.width, self.height
        bad: list[str] = []

        def check(pos: Position, what: str) -> None:
            if not (0 <= pos[0] < w and 0 <= pos[1] < h):
                bad.append(f"{what}: {tuple(pos)} out of bounds (grid {w}x{h})")

        for group in self.terrain:
            for pos in group.positions:
                check(pos, f"terrain[{group.type}]")
        for group in self.enemies:
            if isinstance(group, SlimeGroup):
                for param in group.parameters:
                    check(param.position, "slime")
            else:
                for pos in group.positions:
                    check(pos, group.type)
        for group in self.decorations:
            for pos in group.positions:
                check(pos, f"decoration[{group.type}]")
        for group in self.interactables:
            for param in group.parameters:
                check(param.position, f"pedestal[{group.subtype}]")
        for switch in self.level_switches:
            check(switch.position, "level_switch")

        if bad:
            raise ValueError("out-of-bounds positions:\n  " + "\n  ".join(bad))
        return self
