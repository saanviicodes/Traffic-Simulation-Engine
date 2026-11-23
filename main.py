import pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Traffic Simulator")
clock = pygame.time.Clock()
class Vehicle:
    def __init__(self, x, y, speed):
        self.x=x
        self.y=y
        self.width=50
        self.height=25
        self.speed=speed
    def move(self):
        self.x+=self.speed

        if self.x>800:
            self.x= -self.width

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            (255, 105, 180),
            (self.x, self.y, self.width, self.height)
        )


running=True
cars=[
    Vehicle(150, 245,2),
    Vehicle(250, 245,3),
    Vehicle(350, 245,1)]
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((0, 0, 0))
    pygame.draw.rect(
        screen,
        (50, 50, 50),
        (100, 200, 600, 150)
    )

    for car in cars:
        car.move()
        car.draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
