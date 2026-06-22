from Map.Entities.direction import Direction
from Map.Entities.enemy import Enemy
from Map.Projectiles.melee import Melee


class Zombie(Enemy):
    def __init__(self, position, game):
        super().__init__(position, "zombie/zombie_idle.png", 1, 0.5, (32, 64), game, 100, 20, 50, 75, 4)

        self.attack_elapsed = 0
        self.weapon_damage = 50
        self.sight_range = 300
        self.attack_range = 50
        self.is_attacking = False
        self.attack_added = False
        self.attack_time = 2
        self.to_next_attack = 0
        self.attack_cooldown = 2

        self.load_attack_frames("Map/Textures/enemies/zombie")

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


        if self.attack_elapsed > self.attack_time * 0.5 and not self.attack_added:
            facing = 1 if self.direction == Direction.RIGHT else -1
            self.game.add_projectile(
                Melee(self.game, (self.body.position[0] + facing * (self.size[0]), self.body.position[1]),
                      self.weapon_damage, (self.size[0] / 2, self.size[1] / 2), self.attack_time * 0.45))
            self.attack_added = True
            
        if idx < len(frames):
            self.image = frames[idx]
            self.body.velocity = (0, self.body.velocity.y)
            self.attack_elapsed += game.dt
        else:
            self.is_attacking = False
            self.attack_added = False
            self.to_next_attack = self.attack_cooldown