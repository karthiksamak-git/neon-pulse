import pygame

# Screen settings
WIDTH = 1280
HEIGHT = 720
FPS = 60
TITLE = "Neon Pulse"

# Colors
BG_COLOR = (10, 10, 25)  # Slightly bluer dark background
PLAYER_COLOR = (0, 255, 255) # Cyan
PLAYER_GLOW = (0, 200, 255)
BULLET_COLOR = (255, 0, 255) # Magenta
ENEMY_COLOR = (255, 50, 50)  # Red
PARTICLE_COLORS = [(255, 255, 255), (0, 255, 255), (255, 0, 255), (255, 255, 0)]

# Player settings
PLAYER_SPEED = 5
PLAYER_SIZE = 20
PLAYER_HEALTH = 100
PLAYER_RECOIL = 5

# Bullet settings
BULLET_SPEED = 15
BULLET_LIFETIME = 1000
SHOOT_COOLDOWN = 120

# Enemy settings
ENEMY_SPEED = 3.5
ENEMY_SPAWN_RATE = 60 # Frames

# Layer settings
LAYER_BG = 0
LAYER_BULLET = 1
LAYER_PLAYER = 2
LAYER_ENEMY = 3
LAYER_UI = 4
