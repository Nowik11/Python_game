from typing import override

import pygame
import pymunk

from Map.Entities.direction import Direction
from Map.Entities.entity import Entity
from Map.collision_types import CollisionTypes


class Player(Entity):
    def __init__(self,position,game):
        super().__init__(position,"Map/Textures/warrior/warrior_right.png", 1000, 0.8, (32,64), game )

        #movement and collisions
        self.speed_x = 200
        self.speed_y = 200

        self.direction:Direction = Direction.LEFT
        self.shape.collision_type = CollisionTypes.PLAYER.value

        self.shape.filter = pymunk.ShapeFilter(
            categories = CollisionTypes.PLAYER.value,
            mask = pymunk.ShapeFilter.ALL_MASKS()
        )


        #potentialy removable jump parameters
        self.is_jumping = False
        self.can_jump = False
        self.max_jump_time = 16
        self.current_jump_frames = 0
        self.space_pressed_last_frame = False

        #game stats
        self.health = 100
        self.health_max = 100
        self.damage_multiplier = 1
        self.coinage = 0

        #technical section
        self.immunity_time = 0

    def is_on_ground(self):
        space = self.shape.space
        if space is None:
            return False

        feet_y = self.body.position.y + self.size[1] / 2
        half_w = self.size[0] / 2 - 2
        for dx in (-half_w, 0, half_w):
            point = (self.body.position.x + dx, feet_y + 1)
            for info in space.point_query(point, 2, pymunk.ShapeFilter()):
                if getattr(info.shape, 'collision_type', None) == CollisionTypes.TILE.value:
                    return True

        return False


    @override
    def add_speed(self, game):

        vx = 0
        vy = self.body.velocity.y

        if game.keys[game.settings.keymap.move_left]:  # Left movement
            vx = -self.speed_x
            self.direction = Direction.LEFT
        if game.keys[game.settings.keymap.move_right]:  # Right movement
            vx = self.speed_x
            self.direction = Direction.RIGHT

        if game.keys[game.settings.keymap.look_up]:
            self.direction = Direction.UP

        if game.keys[game.settings.keymap.look_down]:
            self.direction = Direction.DOWN

        # Logika skoku TODO : przepisać to
        self.can_jump = self.is_on_ground()

        if game.keys[game.settings.keymap.jump]:
            if self.can_jump and not self.space_pressed_last_frame:
                # Rozpoczęcie skoku
                self.is_jumping = True
                self.current_jump_frames = 0

            if self.is_jumping:
                self.current_jump_frames += 1
                # Zastosowanie siły skoku
                vy = -self.speed_y

                if self.current_jump_frames >= self.max_jump_time:
                    self.is_jumping = False

            self.space_pressed_last_frame = True
        else:
            
            self.space_pressed_last_frame = False
            if not self.can_jump:
                self.is_jumping = False

        # Ustawienie prędkości
        self.body.velocity = (vx, vy)

        self.immunity_time = max(self.immunity_time-game.dt, 0)

    def collect_coin(self, value):
        self.coinage += value

    def heal(self, amount):
        self.health = min(self.health + amount, self.health_max)

    def full_heal(self):
        self.health = self.health_max

    def take_damage(self, amount):
        if self.immunity_time == 0:
            self.health -= amount
            if self.health <= 0:
                self.die()
            self.immunity_time = 0.5

    def die(self):
        pass

