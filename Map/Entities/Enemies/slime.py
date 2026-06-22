import os
import re

from Map.Entities.direction import Direction
from Map.Entities.enemy import Enemy


class Slime(Enemy):

    def __init__(self, position, move_borders, game):
        super().__init__(position, 'slime/slime_idle.png', 1, 0.5, (32, 32), game, 20, 10,  0,50,1)

        self.move_borders = move_borders


    def add_speed(self,game):
        if self.direction == Direction.RIGHT:
            self.body.velocity = (self.movement_speed, self.body.velocity.y)
            if self.body.position.x > self.move_borders[1]:
                self.direction = Direction.LEFT
        else:
            self.body.velocity = (-self.movement_speed, self.body.velocity.y)
            if self.body.position.x < self.move_borders[0]:
                self.direction = Direction.RIGHT

