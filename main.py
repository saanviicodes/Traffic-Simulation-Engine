import pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Traffic Simulator")
clock = pygame.time.Clock()
class Vehicle:
    def __init__(self, x, y, speed, direction):
        self.x = x
        self.y = y
        self.speed=speed
        self.direction=direction
        if direction == "up" or direction == "down":
            self.width = 25
            self.height = 50
        else:
            self.width = 50
            self.height = 25

    def move(self):
        if self.direction == "right":
            self.x += self.speed
            if self.x > 800:
                self.x = -self.width
        elif self.direction == "left":
            self.x -= self.speed
            if self.x < -self.width:
                self.x = 800

        elif self.direction == "down":
            self.y += self.speed
            if self.y > 600:
                self.y = -self.height
            
        elif self.direction == "up":
            self.y -= self.speed
            if self.y < -self.height:
                self.y = 600
    def draw(self, screen):
        pygame.draw.rect(
            screen,
            (255, 105, 180),
            (self.x, self.y, self.width, self.height)
        )
class Intersection:
    def __init__(self, vehicles):
        self.vehicles = vehicles
    def update(self):
        for vehicle in self.vehicles:
            vehicle.move()
    def draw(self, screen):
        pygame.draw.rect(screen, (50, 50, 50), (0, 225, 800, 150))
        pygame.draw.rect(screen, (50, 50, 50), (325, 0, 150, 600))
        for x in range(0, 800, 40):
            if x < 325 or x > 475:
                pygame.draw.rect(screen, (255, 255, 255), (x, 298, 20, 4))
        for y in range(0, 600, 40):
            if y < 225 or y > 375:
                pygame.draw.rect(screen, (255, 255, 255), (398, y, 4, 20))
        for vehicle in self.vehicles:
            vehicle.draw(screen)
running=True
cars=[
    Vehicle(150,250,2,"right"),
    Vehicle(250,250,3,"left"),
    Vehicle(350,450,4,"up")]
intersection = Intersection(cars)
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((0, 0, 0))
    intersection.update()
    intersection.draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
