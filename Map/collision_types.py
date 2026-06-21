from enum import Enum


class CollisionTypes(Enum):
    """Collision types for the game."""
    NOTHING = 0
    PLAYER = 1
    TILE = 2
    ENEMY = 4
    COLLECTABLE = 8
    PROJECTILE = 16
    INTERACTABLE = 32
    LEVEL_SWITCH = 64