from Map.Projectiles.projectile import Projectile
from Map.collision_types import CollisionTypes

class CollisionHandler:
    """
    Simple class to handle collision, different than pymunk generic
    """

    def __init__(self, game):
        self.game = game

    def setup_collision_handlers(self):
        """
        Sets up all custom collision handling for the game
        """
        # Collision handler for player and collectable.
        self.game.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.COLLECTABLE.value,
            begin=self.collect_collectable,
        )

        # Collision handler for player and enemy.
        self.game.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.ENEMY.value,
            begin=self.hit_target
        )

        # Collision handler for projectiles and players
        self.game.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.PROJECTILE.value,
            begin=self.hit_target
        )

        # Collision handler for projectiles and enemy
        self.game.space.on_collision(
            CollisionTypes.ENEMY.value,
            CollisionTypes.PROJECTILE.value,
            begin=self.hit_target
        )

        # Projectile hitting ground
        self.game.space.on_collision(
            CollisionTypes.PROJECTILE.value,
            CollisionTypes.TILE.value,
            begin=self.destroy_projectile

        )

        self.game.space.on_collision(
            CollisionTypes.PROJECTILE.value,
            CollisionTypes.LEVEL_SWITCH.value,
            begin=self.destroy_projectile

        )

        # Player interaction with interactables
        self.game.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.INTERACTABLE.value,
            pre_solve=self.interact

        )

        # Player interaction with level switch
        self.game.space.on_collision(
            CollisionTypes.PLAYER.value,
            CollisionTypes.LEVEL_SWITCH.value,
            begin=self.switch_level
        )


    def switch_level(self, arbiter, space, data):
        """
        Prepares level switching after collision with level switch
        :param arbiter:
        :param space:
        :param data:
        :return:
        """
        level_switch = arbiter.shapes[1].sprite

        self.game.change_level_stats = (level_switch.destination_level, level_switch.player_spawn_position)

        arbiter.process_collision = False


    def interact(self, arbiter, space, data):
        """
        Performs interaction after collision with interactable object
        :param arbiter:
        :param space:
        :param data:
        :return:
        """
        player_shape = arbiter.shapes[0]
        interactable_shape = arbiter.shapes[1]
        player = player_shape.sprite
        interactable = interactable_shape.sprite

        if player.interacted:
            interactable.interact(self.game)

        arbiter.process_collision = False


    def destroy_projectile(self, arbiter, space, data):
        """
        Destroys projectile after collision with terrain
        :param arbiter:
        :param space:
        :param data:
        :return:
        """
        projectile_shape, _ = arbiter.shapes
        projectile = projectile_shape.sprite
        if projectile in self.game.projectiles:
            projectile.destroy()
        arbiter.process_collision = False


    def collect_collectable(self, arbiter, space, data):
        """
        Collects collectable object after collision with collectable object
        :param arbiter:
        :param space:
        :param data:
        :return:
        """
        _, collectable = arbiter.shapes
        self.game.collectables_to_remove.append(collectable)
        arbiter.process_collision = False


    def hit_target(self, arbiter, space, data):
        """
        Performs damage resolution for on lines :
        Projectile  ->  Entity
        Enemy -> Player ( contact damage )
        :param arbiter:
        :param space:
        :param data:
        :return:
        """
        target_shape, damager_shape = arbiter.shapes
        target = target_shape.sprite
        damager = damager_shape.sprite

        # a projectile must not hit the entity that fired it
        if getattr(damager, "owner", None) is target:
            arbiter.process_collision = False
            return

        target.take_damage(damager.damage)
        arbiter.process_collision = False

        if isinstance(damager, Projectile):
            damager.destroy()
