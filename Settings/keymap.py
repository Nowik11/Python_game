from dataclasses import dataclass
import pygame

@dataclass
class Keymap:
    move_left = pygame.K_a
    move_right = pygame.K_d
    look_up = pygame.K_w
    look_down = pygame.K_s
    jump = pygame.K_SPACE
    attack = pygame.K_q
    interact = pygame.K_e
    escape = pygame.K_ESCAPE
    inventory = pygame.K_i
    change_weapon_slot_up = pygame.K_r
    change_weapon_slot_down = pygame.K_f