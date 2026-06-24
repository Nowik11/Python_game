"""Unit tests for the level loading"""

import json
import pathlib

import pytest
from pydantic import ValidationError

from Levels.Levels_Data.schema import LevelSchema, SlimeGroup, PointEnemyGroup


def base(**overrides):
    """A minimal valid level; override individual sections per test."""
    data = {
        "width": 5,
        "height": 5,
        "block_size": 32,
        "terrain": [{"type": "stone_center", "positions": [[0, 0]]}],
    }
    data.update(overrides)
    return data


def test_valid_minimal_level():
    level = LevelSchema.model_validate(base())
    assert level.width == 5
    assert level.block_size == 32
    assert level.terrain[0].type == "stone_center"


def test_missing_terrain_key_rejected():
    data = base()
    del data["terrain"]
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(data)


def test_empty_terrain_rejected():
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(base(terrain=[]))


def test_unknown_terrain_type_rejected():
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(
            base(terrain=[{"type": "not_a_tile", "positions": [[0, 0]]}])
        )


@pytest.mark.parametrize("pos", [[5, 0], [0, 5], [-1, 0], [0, -1]])
def test_out_of_bounds_position_rejected(pos):
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(
            base(terrain=[{"type": "stone_center", "positions": [pos]}])
        )


@pytest.mark.parametrize("pos", [[1], [1, 2, 3], "x", [1, "a"]])
def test_malformed_position_rejected(pos):
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(
            base(terrain=[{"type": "stone_center", "positions": [pos]}])
        )


@pytest.mark.parametrize("size", [0, -3])
def test_non_positive_dimensions_rejected(size):
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(base(width=size))


def test_slime_group():
    level = LevelSchema.model_validate(
        base(enemies=[
            {"type": "slime",
             "parameters": [{"position": [1, 1], "move_borders": [0, 3]}]}
        ])
    )
    assert isinstance(level.enemies[0], SlimeGroup)


def test_point_enemy_group():
    level = LevelSchema.model_validate(
        base(enemies=[{"type": "zombie", "positions": [[1, 1], [2, 2]]}])
    )
    assert isinstance(level.enemies[0], PointEnemyGroup)
    assert level.enemies[0].positions == [(1, 1), (2, 2)]


def test_unsupported_enemy_rejected():
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(
            base(enemies=[{"type": "dragon", "positions": [[1, 1]]}])
        )


def test_unknown_pedestal_subtype_rejected():
    with pytest.raises(ValidationError):
        LevelSchema.model_validate(
            base(interactables=[{
                "type": "pedestal", "subtype": "magic",
                "parameters": [{"position": [1, 1], "cost_range": [1, 1], "boost_value": 1}],
            }])
        )


def test_shipped_level0_is_valid():
    raw = json.loads(
        pathlib.Path("Levels/Levels_Data/level0.json").read_text(encoding="utf-8")
    )
    level = LevelSchema.model_validate(raw)
    assert (level.width, level.height) == (40, 40)
    assert level.terrain


