from dataclasses import dataclass
from typing import override

import pygame
import pymunk

from Map.Entities.direction import Direction
from Map.Entities.entity import Entity
from Map.Weapons.weapon import Weapon, ProjectileEmitted
from Map.collision_types import CollisionTypes
from paths import resource_path

@dataclass
class TextureWrapper:
    textures : dict = None


class Player(Entity):
    """
    Class implementing player character to the game
    """

    def __init__(self,position,game):
        super().__init__(position,"Map/Textures/warrior/warrior_right.png", 1, 0, (16,55), game )

        try :
            image_wand_right = pygame.image.load(resource_path("Map/Textures/warrior/warrior_wand.png"))
            image_wand_left  = pygame.transform.flip(image_wand_right, True, False)

            image_bow_right = pygame.image.load(resource_path("Map/Textures/warrior/warrior_bow.png"))
            image_bow_left = pygame.transform.flip(image_bow_right, True, False)
        except pygame.error as e:
            print(f"couldn't load textures for player : {e}")
            raise RuntimeError("Missing player textures")




        self.textures = {
            "sword": [self.image_right, self.image_left],
            "wand" : [image_wand_right, image_wand_left],
            "bow" : [image_bow_right, image_bow_left],
        }



        #movement and collisions
        self.speed_x = 175
        self.speed_y = 200

        self.direction:Direction = Direction.RIGHT
        self.is_looking_up = False
        self.shape.collision_type = CollisionTypes.PLAYER.value

        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.PLAYER.value,
            mask = pymunk.ShapeFilter.ALL_MASKS()
        )


        #jump parameters
        self.is_jumping = False
        self.can_jump = False
        self.max_jump_time = 0.27
        self.current_jump_time = 0
        self.space_pressed_last_frame = False

        #game stats
        self.health = 100
        self.health_max = 100
        self.damage_multiplier = 1
        self.coinage = 0
        self.weapons = [
            Weapon("sword","",ProjectileEmitted.MELEE, 20, self.game,0.5),
            Weapon("bow","",ProjectileEmitted.ARROW, 25, self.game,1,400),
            Weapon("wand","",ProjectileEmitted.MAGIC_ORB, 30, self.game,1.5,150)

        ]
        self.chosen_weapon = 0

        self.immunity_time = 0
        self.is_attacking = False
        self.attack_time = 0.25
        self.attack_elapsed = 0
        self.attack_cooldown = 0
        self.switch_cooldown = 0
        self.interacted = False


        self.load_attack_frames("Map/Textures/warrior")


    def is_on_ground(self):
        """
        Function checking if player has a Tile beneath
        :return:
        """
        space = self.shape.space
        if space is None:
            return False

        feet_y = self.body.position.y + self.size[1] / 2
        half_w = self.size[0] / 2 - 2
        for dx in (-half_w  + 1, 0, half_w -1 ):
            point = (self.body.position.x + dx, feet_y + 1)
            for info in space.point_query(point, 2, pymunk.ShapeFilter()):
                if getattr(info.shape, 'collision_type', None) == CollisionTypes.TILE.value:
                    return True

        return False


    @override
    def add_speed(self, game):
        """
        performs updates for player parameters in game loop
        :param game:
        :return:
        """


        #decrease all cooldowns
        self.immunity_time = max(self.immunity_time - game.dt, 0)
        self.attack_cooldown = max(self.attack_cooldown - game.dt, 0)
        self.switch_cooldown = max(self.switch_cooldown - game.dt, 0)

        self.interacted = False

        #if attack animation is played block other actions
        if self.is_attacking:
            self._advance_attack()
            return

        vx = 0
        vy = self.body.velocity.y

        if game.state.move_left:  # Left movement
            vx = -self.speed_x
            self.direction = Direction.LEFT
        if game.state.move_right:  # Right movement
            vx = self.speed_x
            self.direction = Direction.RIGHT

        if game.state.look_up: # looking up
            self.is_looking_up = True
        else:
            self.is_looking_up = False # looking down ( not used )

        #check if can jump
        self.can_jump = self.is_on_ground()


        #perform jump logic
        if game.state.jump:
            if self.can_jump and not self.space_pressed_last_frame:

                self.is_jumping = True
                self.current_jump_time = 0

            if self.is_jumping:
                self.current_jump_time += game.dt

                vy = -self.speed_y

                if self.current_jump_time >= self.max_jump_time:
                    self.is_jumping = False

            self.space_pressed_last_frame = True
        else:
            
            self.space_pressed_last_frame = False
            if not self.can_jump:
                self.is_jumping = False
        #perform attack
        if game.state.attack and self.attack_cooldown == 0:
            self.attack()

        #change weapons
        if game.state.change_weapon_slot_up:
            self.change_weapon(True)
        if game.state.change_weapon_slot_down:
            self.change_weapon(False)

        #interact
        if game.state.interact:

            self.interacted = True
        #apply speed
        self.body.velocity = (vx, vy)


    def collect_coin(self, value):
        """
        Increase coinage by value
        :param value:
        :return:
        """
        self.coinage += value

    def pay(self, value) -> bool:
        """
        If has enough money to pay, decrease coinage by value and return true else return false
        :param value:
        :return:
        """
        if self.coinage >= value:
            self.coinage -= value
            return True
        else:
            return False


    def heal(self, amount):
        """
        Increase player health by amount up to max health
        :param amount:
        :return:
        """
        self.health = min(self.health + amount, self.health_max)

    def full_heal(self):
        """
        Set player health to max health
        :return:
        """
        self.health = self.health_max

    def take_damage(self, amount):
        """
        Apply damage to player, if health <= 0 than perform die action
        :param amount:
        :return:
        """
        if self.immunity_time == 0:
            self.health -= amount
            self.flash_damage()
            self.game.play_sound("take_damage")
            if self.health <= 0:
                self.die()
            self.immunity_time = 0.5

    def increase_max_health(self, value):
        """
        Increase player max health by value and apply full heal
        :param value:
        :return:
        """
        self.health_max += value
        self.health = self.health_max

    def increase_dmg_mult(self,value):
        """
        Increase player dmg multiplier by value
        :param value:
        :return:
        """
        self.damage_multiplier +=value

    def die(self):
        self.game.play_sound("death")
        self.game.set_dead_state()

    def attack(self):
        """
        Start attack, if ranged weapon is used, spawn a projectile and apply cooldown
        If melee, start melee animation
        :return:
        """
        facing = 1 if self.direction == Direction.RIGHT else -1
        spawn_pos = (self.body.position[0] + facing*(self.size[0]/2),self.body.position[1])
        velocity = (facing, 0) if not self.is_looking_up else (0, -1)
        chosen_weapon = self.weapons[self.chosen_weapon]
        projectile = chosen_weapon.spawn_projectile(spawn_pos, self.damage_multiplier, velocity,facing, self)
        self.game.add_projectile(projectile)
        self.game.play_sound("attack")

        if chosen_weapon.projectile == ProjectileEmitted.MELEE:
            self.is_attacking = True
        self.attack_cooldown =chosen_weapon.cooldown

    def _advance_attack(self):
        """
        Display melee attack animation
        :return:
        """

        frames = self.attack_frames_left if self.direction == Direction.LEFT else self.attack_frames_right
        frame_time = self.attack_time / len(frames)
        idx = int(self.attack_elapsed / frame_time)

        if idx < len(frames):
            self.image = frames[idx]
            self.body.velocity = (0, self.body.velocity.y)
            self.attack_elapsed += self.game.dt
        else:
            self.is_attacking = False
            self.attack_elapsed = 0

    def change_weapon(self, forward):
        """
        Changes currently chosen weapon based on direction ( forward or backward )
        :param forward:
        :return:
        """
        if self.switch_cooldown > 0:
            return
        if forward:
            self.chosen_weapon = (self.chosen_weapon + 1 ) % len(self.weapons)
        else :
            self.chosen_weapon = (self.chosen_weapon - 1 ) % len(self.weapons)

        self.image_right, self.image_left = self.textures[self.weapons[self.chosen_weapon].name]
        self.image = self.image_right if self.direction == Direction.RIGHT else self.image_left
        self.switch_cooldown = 0.25

    def to_dict(self) -> dict:
        """
        Return player stats to be saved
        :return:
        """
        return {
            "position": (float(self.body.position.x), float(self.body.position.y)),
            "health": self.health,
            "health_max": self.health_max,
            "damage_multiplier": self.damage_multiplier,
            "coinage": self.coinage,
        }

    @staticmethod
    def from_dict(data: dict, game):
        """
        Create player object from player data
        :param data:
        :param game:
        :return:
        """
        pos = tuple(data.get("position", (0.0, 0.0)))
        player = Player(pos, game)

        player.health = data.get("health", player.health)
        player.health_max = data.get("health_max", player.health_max)
        player.damage_multiplier = data.get("damage_multiplier", player.damage_multiplier)
        player.coinage = data.get("coinage", player.coinage)

        return player

