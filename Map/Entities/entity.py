

import pygame
import pymunk

from Map.Entities.direction import Direction
from Map.collision_types import CollisionTypes


class Entity(pygame.sprite.Sprite):
    def __init__(self, position, image_path, mass, friction, size, game):
        super().__init__()

        try:
            self.image_right = pygame.image.load(image_path).convert_alpha()
        except pygame.error as e:
            print(f"Error loading player image: {e}")
            self.image_right = pygame.Surface(size)
            self.image_right.fill((0, 128, 255))

        self.image_left = pygame.transform.flip(self.image_right, True, False)

        self.image = self.image_right
        self.size = size
        self.rect = self.image.get_rect(center=position)
        self.game = game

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

    def update(self, game):
        self.rect.center = self.body.position
        self.add_speed(game)

        if self.direction ==  Direction.RIGHT:
            self.image = self.image_right
        elif self.direction == Direction.LEFT:
            self.image = self.image_left

    def add_speed(self, game):
        pass



