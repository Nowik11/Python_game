import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()

        try:
            self.image = pygame.image.load("Map/Textures/player.png").convert_alpha()
        except pygame.error as e:
            print(f"Error loading player image: {e}")
            self.image = pygame.Surface((32, 32))
            self.image.fill((0, 128, 255))

        self.rect = self.image.get_rect(topleft=(x,y))
        self.velocity = pygame.math.Vector2(0, 0)
        self.speed_x = 200
        self.speed_y = 225
        self.gravity = 750
        self.is_jumping = False
        self.can_jump = False
        self.max_jump_frames = 16
        self.current_jump_frames = 0
        self.space_pressed_last_frame = False


    def update(self, dt, loaded_tiles):
        keys = pygame.key.get_pressed()
        self.velocity.x = 0

        if keys[pygame.K_LEFT]: # Left movement
            self.velocity.x = -self.speed_x
        if keys[pygame.K_RIGHT]: # Right movement
            self.velocity.x = self.speed_x

        self.rect.x += self.velocity.x * dt

        # Correcting position if entered into a tile during horizontal movement
        for tile in loaded_tiles:
            if self.rect.colliderect(tile.rect):
                if self.velocity.x > 0:
                    self.rect.right = tile.rect.left
                elif self.velocity.x < 0:
                    self.rect.left = tile.rect.right

        if keys[pygame.K_SPACE] :

            if not self.space_pressed_last_frame and self.can_jump:
                self.is_jumping = True
                self.current_jump_frames = 0
                self.can_jump = False

            if self.is_jumping and self.current_jump_frames < self.max_jump_frames:
                self.velocity.y = -self.speed_y
                self.current_jump_frames += 1

            self.space_pressed_last_frame = True
        else:
            self.space_pressed_last_frame = False
            self.is_jumping = False

        # Apply gravity
        self.velocity.y += self.gravity * dt
        self.rect.y += self.velocity.y * dt
        # Correcting position if entered into a tile during vertical movement
        for tile in loaded_tiles:

            if self.rect.colliderect(tile.rect):

                if self.velocity.y < 0:
                    self.velocity.y = 0
                    self.rect.top = tile.rect.bottom
                elif self.velocity.y > 0:
                    self.velocity.y = 0
                    self.rect.bottom = tile.rect.top
                    self.can_jump = True
