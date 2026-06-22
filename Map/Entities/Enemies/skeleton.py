import math

from Map.Entities.direction import Direction
from Map.Entities.enemy import Enemy
from Map.Projectiles.arrow import Arrow


class Skeleton(Enemy):
    def __init__(self, position, game):
        super().__init__(position, "skeleton/skeleton_idle.png",1,0.5,(32,64), game, 60, 20, 50,100,3)

        self.attack_elapsed = 0
        self.weapon_damage = 30
        self.arrow_v = 450
        self.sight_range = 800
        self.attack_range = 600
        self.is_attacking = False
        self.attack_time = 0.5
        self.to_next_attack = 0
        self.attack_cooldown = 2

        self.load_attack_frames("Map/Textures/enemies/skeleton")

    def add_speed(self, game):
        range_to_player = game.check_distance_to_player(self)

        if not self.is_attacking:
            self.to_next_attack = max(0, self.to_next_attack - game.dt)

            if self.body.position.x > self.game.player.body.position.x:
                self.direction = Direction.LEFT
            else:
                self.direction = Direction.RIGHT

        if self.is_attacking:
            self._advance_attack(game)

        elif range_to_player < self.attack_range:
            if self.to_next_attack == 0:
                self.attack(game)

        elif range_to_player < self.sight_range:

            if self.body.position.x > self.game.player.body.position.x:
                self.body.velocity = (-self.movement_speed, self.body.velocity.y)
            else:
                self.body.velocity = (self.movement_speed, self.body.velocity.y)
        else:
            pass

    def attack(self, game):

        self.is_attacking = True
        self.attack_elapsed = 0.0
        self._advance_attack(game)

    def _advance_attack(self, game):
        frames = self.attack_frames_left if self.direction == Direction.LEFT else self.attack_frames_right
        frame_time = self.attack_time / len(frames)
        idx = int(self.attack_elapsed / frame_time)

        if idx < len(frames):
            self.image = frames[idx]
            self.body.velocity = (0, self.body.velocity.y)
            self.attack_elapsed += game.dt
        else:
            self.is_attacking = False

            player_pos = self.game.player.body.position

            facing = 1 if player_pos.x >= self.body.position.x else -1
            self.direction = Direction.RIGHT if facing == 1 else Direction.LEFT
            self.image = self.image_right if self.direction == Direction.RIGHT else self.image_left

            spawn_pos = (self.body.position.x + facing * (self.size[0] / 2 + 16), self.body.position.y )

            # aim: unit vector from the arrow toward the player, scaled by arrow speed
            dx = player_pos.x - spawn_pos[0]
            dy = player_pos.y - spawn_pos[1]
            dist = math.hypot(dx, dy) or 1.0


            #count for gravity of the arrow
            arrow_velocity = (dx / dist * self.arrow_v , dy / dist * self.arrow_v)

            arrow_velocity = (arrow_velocity[0],arrow_velocity[1] - dx * self.game.space.gravity[1]/(2*arrow_velocity[0]))

            self.game.add_projectile(Arrow(self.game, spawn_pos, arrow_velocity, self.weapon_damage, self))
            self.to_next_attack = self.attack_cooldown