import pygame
import random
import math
from settings import *

vec = pygame.math.Vector2

def draw_glow_circle(surf, color, center, radius, glow_radius):
    target_rect = pygame.Rect(center[0] - glow_radius, center[1] - glow_radius, glow_radius * 2, glow_radius * 2)
    shape_surf = pygame.Surface(target_rect.size, pygame.SRCALPHA)
    pygame.draw.circle(shape_surf, color, (glow_radius, glow_radius), radius)
    
    # Simple glow effect by drawing larger, more transparent circles
    for i in range(3):
        alpha = 100 - (i * 30)
        if alpha < 0: alpha = 0
        glow_color = (*color[:3], alpha)
        pygame.draw.circle(shape_surf, glow_color, (glow_radius, glow_radius), radius + (i * 4))
    
    surf.blit(shape_surf, target_rect)

class Player(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        self._layer = LAYER_PLAYER
        self.groups = game.all_sprites
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pygame.Surface((PLAYER_SIZE * 2, PLAYER_SIZE * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.pos = vec(x, y)
        self.rect.center = self.pos
        self.vel = vec(0, 0)
        self.rot = 0
        self.last_shot = 0
        self.health = PLAYER_HEALTH

    def get_keys(self):
        self.vel = vec(0, 0)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel.x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel.x = PLAYER_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vel.y = -PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.vel.y = PLAYER_SPEED
        if self.vel.length() > 0:
            self.vel = self.vel.normalize() * PLAYER_SPEED

    def rotate(self):
        mouse_pos = pygame.mouse.get_pos()
        rel_x, rel_y = mouse_pos[0] - self.pos.x, mouse_pos[1] - self.pos.y
        self.rot = -math.degrees(math.atan2(rel_y, rel_x))

    def update(self):
        self.get_keys()
        self.rotate()
        self.pos += self.vel
        
        # Keep inside screen
        if self.pos.x < 0: self.pos.x = 0
        if self.pos.x > WIDTH: self.pos.x = WIDTH
        if self.pos.y < 0: self.pos.y = 0
        if self.pos.y > HEIGHT: self.pos.y = HEIGHT
        
        self.rect.center = self.pos
        
        # Shoot with SPACE
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            now = pygame.time.get_ticks()
            if now - self.last_shot > SHOOT_COOLDOWN:
                self.last_shot = now
                dir = vec(1, 0).rotate(-self.rot)
                Bullet(self.game, self.pos + dir * PLAYER_SIZE, dir)
                
                # Recoil Physics
                self.pos -= dir * PLAYER_RECOIL
                
                # Muzzle Flash / Particles
                for _ in range(4):
                    p = Particle(self.game, self.pos + dir * PLAYER_SIZE, (255, 255, 255))
                    p.vel += dir * 5 
                    p.lifetime = 100

        # Engine Trail (always on if moving, or just random)
        if self.vel.length() > 0 or random.random() < 0.1:
            p = Particle(self.game, self.pos - vec(1,0).rotate(-self.rot) * 15, random.choice(PARTICLE_COLORS))
            p.lifetime = 150
            p.vel = -vec(1,0).rotate(-self.rot) * 2 + vec(random.uniform(-1, 1), random.uniform(-1, 1))

    def draw(self, surface):
        # Draw a sleek ship
        angle_rad = math.radians(-self.rot)
        
        # Main body points
        head = self.pos + vec(PLAYER_SIZE, 0).rotate(-self.rot)
        rear_l = self.pos + vec(-PLAYER_SIZE, -PLAYER_SIZE*0.7).rotate(-self.rot)
        rear_r = self.pos + vec(-PLAYER_SIZE, PLAYER_SIZE*0.7).rotate(-self.rot)
        rear_c = self.pos + vec(-PLAYER_SIZE*0.5, 0).rotate(-self.rot)
        
        points = [head, rear_r, rear_c, rear_l]
        
        # Draw Glow
        pygame.draw.polygon(surface, PLAYER_COLOR, points)
        pygame.draw.polygon(surface, (255, 255, 255), points, 2)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, game, pos, dir):
        self._layer = LAYER_BULLET
        self.groups = game.all_sprites, game.bullets
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(pos)
        self.vel = dir * BULLET_SPEED
        self.spawn_time = pygame.time.get_ticks()
        
        # Pre-render sleek bullet
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # Elongated pulse
        pygame.draw.circle(self.image, BULLET_COLOR, (20, 20), 5)
        pygame.draw.circle(self.image, (255, 255, 255), (20, 20), 2)
        # Glow halo
        pygame.draw.circle(self.image, (*BULLET_COLOR[:3], 50), (20, 20), 10)
        
        self.rect = self.image.get_rect()
        self.rect.center = self.pos

    def update(self):
        self.pos += self.vel
        self.rect.center = self.pos
        if pygame.time.get_ticks() - self.spawn_time > BULLET_LIFETIME:
            self.kill()
        if self.pos.x < 0 or self.pos.x > WIDTH or self.pos.y < 0 or self.pos.y > HEIGHT:
            self.kill()

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, game, pos):
        self._layer = LAYER_ENEMY
        self.groups = game.all_sprites, game.enemies
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(pos)
        self.vel = vec(0, 0)
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = self.pos
        self.health = 2
        self.rot = 0
        self.rot_speed = random.uniform(-5, 5)

    def update(self):
        # Seek player with slight inertia
        dir = self.game.player.pos - self.pos
        if dir.length() > 0:
            acc = dir.normalize() * 0.2
        else:
            acc = vec(0,0)
            
        self.vel += acc
        if self.vel.length() > ENEMY_SPEED:
            self.vel = self.vel.normalize() * ENEMY_SPEED
            
        self.pos += self.vel
        self.rect.center = self.pos
        self.rot = (self.rot + self.rot_speed) % 360

    def draw(self, surface):
        # Rotating diamond shape
        surf = pygame.Surface((40, 40), pygame.SRCALPHA)
        
        # Create a square and rotate it
        shape_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.rect(shape_surf, ENEMY_COLOR, (0,0,30,30), 2)
        pygame.draw.rect(shape_surf, (*ENEMY_COLOR[:3], 100), (5,5,20,20)) # Fill core
        
        rot_image = pygame.transform.rotate(shape_surf, self.rot)
        rect = rot_image.get_rect(center=(20, 20)) # Center on surf
        surf.blit(rot_image, rect)
        
        surface.blit(surf, (self.pos.x - 20, self.pos.y - 20))

class Particle(pygame.sprite.Sprite):
    def __init__(self, game, pos, color):
        self._layer = LAYER_BULLET # Reuse bullet layer for particles or make new logic
        self.groups = game.all_sprites
        pygame.sprite.Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(pos)
        angle = random.uniform(0, 6.28)
        speed = random.uniform(1, 4)
        self.vel = vec(math.cos(angle), math.sin(angle)) * speed
        self.spawn_time = pygame.time.get_ticks()
        self.lifetime = random.randint(300, 600)
        self.color = color
        self.alpha = 255
        self.rect = pygame.Rect(0, 0, 4, 4)
        self.pos = vec(pos)

    def update(self):
        self.pos += self.vel
        self.rect.center = self.pos
        now = pygame.time.get_ticks()
        if now - self.spawn_time > self.lifetime:
            self.kill()
        
        # Fade out
        self.alpha = max(0, 255 - int((now - self.spawn_time) / self.lifetime * 255))

    def draw(self, surface):
        s = pygame.Surface((4, 4), pygame.SRCALPHA)
        s.fill((*self.color, self.alpha))
        surface.blit(s, self.rect)

class Star:
    def __init__(self, w, h):
        self.pos = [random.randint(0, w), random.randint(0, h)]
        self.vel = random.uniform(0.5, 3.0)
        self.color = random.choice([(255,255,255), (200,200,255), (150,150,150)])
        self.size = random.randint(1, 3)
        self.w = w
        self.h = h

    def update(self):
        self.pos[1] += self.vel
        if self.pos[1] > self.h:
            self.pos[1] = 0
            self.pos[0] = random.randint(0, self.w)
            
    def draw(self, surface):
        # Flickering effect
        alpha = random.randint(100, 255)
        s = pygame.Surface((self.size, self.size))
        s.fill(self.color)
        s.set_alpha(alpha)
        surface.blit(s, self.pos)
