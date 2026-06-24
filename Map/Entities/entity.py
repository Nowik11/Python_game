import os
import re

import pygame
import pymunk

from Map.Entities.direction import Direction
from Map.collision_types import CollisionTypes
from paths import resource_path


class Entity(pygame.sprite.Sprite):
    """
    Default class for all objects that perform some kind of movement during gameplay
    """

    #time when entity is red after being hurt
    hurt_duration = 0.12

    def __init__(self, position, image_path, mass, friction, size, game):
        super().__init__()

        try:
            self.image_right = pygame.image.load(resource_path(image_path)).convert_alpha()
        except pygame.error as e:
            print(f"Error loading player image: {e}")
            self.image_right = pygame.Surface(size)
            self.image_right.fill((0, 128, 255))

        self.image_left = pygame.transform.flip(self.image_right, True, False)

        self.image = self.image_right
        self.size = size
        self.rect = self.image.get_rect(center=position)
        self.game = game

        # render interpolation: smooth out the variable number of fixed
        # physics substeps that run per rendered frame
        self.prev_position = position
        self.render_position = position

        # pymunk physics attributes

        self.body = pymunk.Body(mass, pymunk.moment_for_box(mass, self.size))
        self.body.position = position
        self.body.moment = float("inf")
        self.body.angular_velocity = 0
        self.shape = pymunk.Poly.create_box(self.body, size=self.size)
        self.shape.friction = friction
        self.shape.sprite = self
        self.shape.collision_type = CollisionTypes.NOTHING.value
        self.game.space.add(self.body, self.shape)

        self.direction = Direction.RIGHT
        self.is_attacking = False
        self.hurt_time = 0

        self.attack_frames_right = []
        self.attack_frames_left = []

    def update(self, game):
        """
        Update the position of the entity, smoothing is applied to minimize differences between location in
         physics engine and rendering engine

        :param game:
        :return:
        """

        alpha = getattr(game, "alpha", 1.0)
        px, py = self.prev_position
        cx, cy = self.body.position
        self.render_position = (px + (cx - px) * alpha, py + (cy - py) * alpha)
        self.rect.center = self.render_position
        if self.hurt_time > 0:
            self.hurt_time = max(0, self.hurt_time - game.dt)

        self.add_speed(game)


        if self.is_attacking:
            return

        if self.direction ==  Direction.RIGHT:
            self.image = self.image_right
        elif self.direction == Direction.LEFT:
            self.image = self.image_left

    def flash_damage(self):
        """
        Starts flashing after being damaged
        :return:
        """

        self.hurt_time = self.hurt_duration

    def render_image(self):
        """
        If entity was damaged, render image with red filter applied
        Else return image
        """

        if self.hurt_time <= 0:
            return self.image
        img = self.image.copy()
        img.fill((255, 70, 70, 255), special_flags=pygame.BLEND_RGBA_MULT)  # dim green/blue, keep alpha
        img.fill((150, 0, 0), special_flags=pygame.BLEND_RGB_ADD)           # push red up
        return img

    def add_speed(self, game):
        pass

    def load_attack_frames(self, path):
        """
        Searches for textures containing attack in their names, and loads them
        to animation list
        After that flips and also saves mirrored versions
        :param path:
        :return:
        """


        attack_reg = re.compile(fr".*_attack_.*")

        for file in os.listdir(resource_path(path)):
            if attack_reg.match(file):
                try:
                    self.attack_frames_right.append(pygame.image.load(resource_path(f"{path}/{file}")).convert_alpha())
                except pygame.error as e:
                    print(f"couldn't load {path + file}: {e}")

        for attack_frame in self.attack_frames_right:
            self.attack_frames_left.append(pygame.transform.flip(attack_frame, True, False)
                                           )


