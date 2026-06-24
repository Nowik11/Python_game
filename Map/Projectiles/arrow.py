from Map.Projectiles.projectile import Projectile


class Arrow(Projectile):
    """
    Arrow projectile with collisions and gravity on
    """
    def __init__(self, game, position, velocity, damage, owner=None):
        super().__init__(game, position, velocity, "arrow.png", (14, 5), damage, owner)


