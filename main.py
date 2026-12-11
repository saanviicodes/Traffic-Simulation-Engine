import pygame
import random
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Traffic Simulator")
clock = pygame.time.Clock()
class Vehicle:
    def __init__(self, x, y, speed, direction):
        self.x = x
        self.y = y
        self.max_speed=speed
        self.speed=speed
        self.direction=direction
        self.safe_distance = 60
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
    def __init__(self, traffic_light):
        self.vehicles = []
        self.lanes = {
            "up": [],
            "down": [],
            "left": [],
            "right": []
        }
        self.lane_positions = {
            "right": 260,
            "left": 310,
            "down": 340,
            "up": 435
        }
        self.traffic_light = traffic_light
        self.spawn_timer = 0
        self.spawn_interval = 90
    def add_vehicle(self, vehicle):
        if vehicle.direction in self.lanes:
            self.assign_lane(vehicle)
            self.vehicles.append(vehicle)
            self.lanes[vehicle.direction].append(vehicle)
    def spawn_vehicle(self):
        direction = random.choice(["up", "down", "left", "right"])
        if direction == "right":
            spawn_position = -50
        elif direction == "left":
            spawn_position = 800
        elif direction == "down":
            spawn_position = -50
        else:
            spawn_position = 600
        for vehicle in self.lanes[direction]:
            if direction == "right" and vehicle.x < 60:
                return
            elif direction == "left" and vehicle.x > 740:
                return
            elif direction == "down" and vehicle.y < 60:
                return
            elif direction == "up" and vehicle.y > 540:
                return
        speed = random.randint(2, 4)
        if direction in ["right", "left"]:
            new_vehicle = Vehicle(spawn_position, 0, speed, direction)
        else:
            new_vehicle = Vehicle(0, spawn_position, speed, direction)
        self.add_vehicle(new_vehicle)
    def assign_lane(self, vehicle):
        position = self.lane_positions[vehicle.direction]
        if vehicle.direction in ["right", "left"]:
            vehicle.y = position
        else:
            vehicle.x = position
    def get_gap_ahead(self, vehicle):
        nearest_gap = None
        for other in self.lanes[vehicle.direction]:
            if other == vehicle:
                continue
            if vehicle.direction == "right" and other.x > vehicle.x:
                gap = other.x - (vehicle.x + vehicle.width)
            elif vehicle.direction == "left" and other.x < vehicle.x:
                gap = vehicle.x - (other.x + other.width)
            elif vehicle.direction == "down" and other.y > vehicle.y:
                gap = other.y - (vehicle.y + vehicle.height)
            elif vehicle.direction == "up" and other.y < vehicle.y:
                gap = vehicle.y - (other.y + other.height)
            else:
                continue
            if nearest_gap is None or gap < nearest_gap:
                nearest_gap = gap
        return nearest_gap
    def get_vehicle_count(self):
        return len(self.vehicles)
    def get_lane_count(self, direction):
        return len(self.lanes[direction])
    def update(self):
        for vehicle in self.vehicles:
            gap = self.get_gap_ahead(vehicle)
            if gap is None or gap >= vehicle.safe_distance:
                vehicle.speed = vehicle.max_speed
            elif gap <= 0:
                vehicle.speed = 0
            else:
                vehicle.speed = max(
                0,
                vehicle.max_speed * gap / vehicle.safe_distance
            )
            vehicle.move()
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_vehicle()
            self.spawn_timer = 0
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
        self.traffic_light.draw(screen)

class TrafficLight:
    def __init__(self,x,y):
        self.x = x
        self.y = y
        self.state = "red"
    def draw(self,screen):
        pygame.draw.rect(screen, (30, 30, 30), (self.x, self.y, 30, 70))
        red = (255, 0, 0) if self.state == "red" else (80, 0, 0)
        yellow = (255, 255, 0) if self.state == "yellow" else (80, 80, 0)
        green = (0, 255, 0) if self.state == "green" else (0, 80, 0)
        pygame.draw.circle(screen, red , (self.x + 15, self.y + 12), 8)
        pygame.draw.circle(screen, yellow , (self.x + 15, self.y + 35), 8)
        pygame.draw.circle(screen, green, (self.x + 15, self.y + 58), 8)
    def change_state(self, new_state):
        if new_state in ["red", "yellow", "green"]:
            self.state = new_state
    def get_state(self):
        return self.state
running=True
traffic_light = TrafficLight(500,150)
intersection = Intersection(traffic_light)
intersection.add_vehicle(Vehicle(150, 250, 2, "right"))
intersection.add_vehicle(Vehicle(250, 250, 3, "left"))
intersection.add_vehicle(Vehicle(350, 450, 4, "up"))
intersection.add_vehicle(Vehicle(250, 260, 2, "right"))
intersection.add_vehicle(Vehicle(400, 260, 3, "right"))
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
