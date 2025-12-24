import pygame
import random
import sys
from settings import *
from sprites import *

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.font_name = pygame.font.match_font('arial')
        self.score = 0
        
    def event_reset(self):
        self.stars = []
        for i in range(100):
            self.stars.append(Star(WIDTH, HEIGHT))

    def new(self):
        # start a new game
        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.event_reset() # Init stars
        
        self.player = Player(self, WIDTH / 2, HEIGHT / 2)
        
        self.score = 0
        self.enemy_timer = 0
        self.run()

    def run(self):
        # Game Loop
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            self.events()
            self.update()
            self.draw()

    def update(self):
        self.all_sprites.update()
        
        # Update Stars
        for star in self.stars:
            star.update()
        
        # Spawn enemies
        now = pygame.time.get_ticks()
        if now - self.enemy_timer > 2000 - min(self.score * 5, 1500): # Gets harder
            self.enemy_timer = now
            # Spawn at random edge
            side = random.choice(['top', 'bottom', 'left', 'right'])
            if side == 'top':
                pos = (random.randint(0, WIDTH), -50)
            elif side == 'bottom':
                pos = (random.randint(0, WIDTH), HEIGHT + 50)
            elif side == 'left':
                pos = (-50, random.randint(0, HEIGHT))
            else:
                pos = (WIDTH + 50, random.randint(0, HEIGHT))
            Enemy(self, pos)

        # Hits: Bullet - Enemy
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, bullets in hits.items():
            enemy.health -= 1
            if enemy.health <= 0:
                enemy.kill()
                self.score += 10
                # Explosion Particles
                for _ in range(15):
                    Particle(self, enemy.pos, random.choice(PARTICLE_COLORS))

        # Hits: Player - Enemy
        hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        if hits:
            # Game Over logic
            self.playing = False

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pygame.KEYDOWN:
                 if event.key == pygame.K_ESCAPE:
                     self.playing = False

    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # Draw Stars
        for star in self.stars:
            star.draw(self.screen)
        
        # Draw grid (fainter)
        self.draw_grid()
        
        # Draw sprites manually to use custom draw methods
        for sprite in self.all_sprites:
            if hasattr(sprite, 'draw'):
                sprite.draw(self.screen)
            else:
                self.screen.blit(sprite.image, sprite.rect)
        
        self.draw_text("Score: " + str(self.score), 22, WIDTH / 2, 15)
        pygame.display.flip()
        
    def draw_grid(self):
        for x in range(0, WIDTH, 40):
            pygame.draw.line(self.screen, (20, 20, 40), (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, 40):
            pygame.draw.line(self.screen, (20, 20, 40), (0, y), (WIDTH, y))

    def draw_text(self, text, size, x, y):
        font = pygame.font.Font(self.font_name, size)
        text_surface = font.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        self.screen.blit(text_surface, text_rect)


    def show_go_screen(self):
        self.screen.fill(BG_COLOR)
        self.draw_text("GAME OVER", 48, WIDTH / 2, HEIGHT / 4)
        self.draw_text("Score: " + str(self.score), 22, WIDTH / 2, HEIGHT / 2)
        self.draw_text("Press a key to play again", 22, WIDTH / 2, HEIGHT * 3 / 4)
        pygame.display.flip()
        self.wait_for_key()

    def wait_for_key(self):
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.running = False
                if event.type == pygame.KEYUP:
                    waiting = False

g = Game()
g.show_go_screen()
while g.running:
    g.new()
    g.show_go_screen()

pygame.quit()
