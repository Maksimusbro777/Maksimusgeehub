import pygame
import sys
import random

pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
FPS = 60
clock = pygame.time.Clock()
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

class Zenitka:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 50
        self.width = 50
        self.height = 20
        self.speed = 5
    def move(self, direction):
        if direction == 'left' and self.x > 0: self.x -= self.speed
        elif direction == 'right' and self.x < SCREEN_WIDTH - self.width: self.x += self.speed
    def draw(self):
        pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))

class EnemyPlane:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH - 50)
        self.y = 0
        self.width = 50
        self.height = 20
        self.speed = 2
    def move(self): self.y += self.speed
    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))

zenitka = Zenitka()
enemy_planes = [EnemyPlane() for _ in range(10)]

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]: zenitka.move('left')
    if keys[pygame.K_RIGHT]: zenitka.move('right')
    for plane in enemy_planes:
        plane.move()
        if plane.y > SCREEN_HEIGHT:
            plane.y = 0
            plane.x = random.randint(0, SCREEN_WIDTH - 50)
    for plane in enemy_planes:
        if (plane.x < zenitka.x + zenitka.width and plane.x + plane.width > zenitka.x and
            plane.y < zenitka.y + zenitka.height and plane.y + plane.height > zenitka.y):
            print("Столкновение!")
            pygame.quit()
            sys.exit()
    screen.fill(WHITE)
    zenitka.draw()
    for plane in enemy_planes: plane.draw()
    pygame.display.flip()
    clock.tick(FPS)
