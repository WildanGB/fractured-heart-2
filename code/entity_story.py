import pygame 
from math import sin 


class SpatialGroup(pygame.sprite.Group):
    """Sprite group that can answer "which sprites are near this rect" without scanning all of them.
    Story mode has ~11,000 static obstacles, so checking every one for every enemy each frame was ~13 FPS."""
    CELL = 256

    def __init__(self):
        super().__init__()
        self._grid, self._grid_len = {}, -1

    def nearby(self, rect):
        if self._grid_len != len(self):  # rebuilt lazily when something is added or broken (e.g. grass)
            self._grid = {}
            for sprite in self.sprites():
                hb = sprite.hitbox
                for cx in range(hb.left // self.CELL, hb.right // self.CELL + 1):
                    for cy in range(hb.top // self.CELL, hb.bottom // self.CELL + 1):
                        self._grid.setdefault((cx, cy), []).append(sprite)
            self._grid_len = len(self)
        found = set()
        for cx in range(rect.left // self.CELL, rect.right // self.CELL + 1):
            for cy in range(rect.top // self.CELL, rect.bottom // self.CELL + 1):
                found.update(self._grid.get((cx, cy), ()))
        return found


class Entity(pygame.sprite.Sprite):
    def __init__(self,groups):
        super().__init__(groups)
        self.frame_index = 0
        self.animation_speed = 0.15
        self.direction = pygame.math.Vector2()

    
    def move(self, speed):
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()

        self.hitbox.x += self.direction.x * speed
        self.collision('horizontal')
        self.hitbox.y += self.direction.y * speed
        self.collision('vertical')
        self.rect.center = self.hitbox.center

    def _nearby_obstacles(self):
        group = self.obstacle_sprites
        if hasattr(group, 'nearby'):
            return group.nearby(self.hitbox.inflate(8, 8))
        return group

    def collision(self, direction):
        if direction == 'horizontal':
            for sprite in self._nearby_obstacles():
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.x > 0:  # moving right
                        self.hitbox.right = sprite.hitbox.left
                    if self.direction.x < 0:  # moving left
                        self.hitbox.left = sprite.hitbox.right

        if direction == 'vertical':
            for sprite in self._nearby_obstacles():
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.y > 0:  # moving down
                        self.hitbox.bottom = sprite.hitbox.top
                    if self.direction.y < 0:  # moving up
                        self.hitbox.top = sprite.hitbox.bottom

    def wave_value(self):
        value = sin(pygame.time.get_ticks())
        if value >= 0: 
            return 255
        else: 
            return 0
