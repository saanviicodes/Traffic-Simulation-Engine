import pygame
import random
import csv
random.seed(42)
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
        self.waiting_frames = 0
        self.counted = False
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
        self.total_vehicles_passed = 0
        self.total_queue_sum = 0
        self.queue_samples = 0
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
        self.font = pygame.font.SysFont("Arial", 20)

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
    
    def get_queue_count(self, direction):
        count = 0
        for vehicle in self.lanes[direction]:
            if vehicle.speed <= 0.5:
                if direction == "right" and vehicle.x <= 265:
                    count += 1
                elif direction == "left" and vehicle.x >= 485:
                    count += 1
                elif direction == "down" and vehicle.y <= 165:
                    count += 1
                elif direction == "up" and vehicle.y >= 385:
                    count += 1
        return count

    def get_total_queue(self):
        total = 0
        for direction in ["right", "left", "up", "down"]:
            total += self.get_queue_count(direction)
        return total

    def get_average_wait(self):
        if len(self.vehicles) == 0:
            return 0
        total_wait = 0
        for vehicle in self.vehicles:
            total_wait += vehicle.waiting_frames
        average_frames = total_wait / len(self.vehicles)
        return average_frames / 60

    def is_inside_intersection(self, vehicle):
        return (
            vehicle.x < 475
            and vehicle.x + vehicle.width > 325
            and vehicle.y < 375
            and vehicle.y + vehicle.height > 225
        )

    def is_exit_clear(self, vehicle):
        for other in self.lanes[vehicle.direction]:
            if other == vehicle:
                continue

            if vehicle.direction == "right":
                if 475 <= other.x <= 535:
                    return False

            elif vehicle.direction == "left":
                if 265 <= other.x <= 325:
                    return False

            elif vehicle.direction == "down":
                if 375 <= other.y <= 435:
                    return False

            elif vehicle.direction == "up":
                if 175 <= other.y <= 225:
                    return False

        return True

    def get_signal_gap(self, vehicle):
        if self.is_inside_intersection(vehicle):
            return None

        state = self.traffic_light.get_state(vehicle.direction)

        if state == "green" and self.is_exit_clear(vehicle):
            return None

        if vehicle.direction == "right":
            if vehicle.x <= 265:
                return 265 - vehicle.x

        elif vehicle.direction == "left":
            if vehicle.x >= 485:
                return vehicle.x - 485

        elif vehicle.direction == "down":
            if vehicle.y <= 165:
                return 165 - vehicle.y

        elif vehicle.direction == "up":
            if vehicle.y >= 385:
                return vehicle.y - 385

        return None
    def get_average_queue(self):
        if self.queue_samples == 0:
            return 0
        return self.total_queue_sum / self.queue_samples    
    def save_results(self):
        with open("traffic_results.csv", "a", newline="") as file:
            writer = csv.writer(file)
            if file.tell() == 0:
                writer.writerow([
                    "Mode",
                    "Spawn Interval",
                    "Average Wait (s)",
                    "Average Queue",
                    "Vehicles Passed"
                ])
            writer.writerow([
                self.traffic_light.mode,
                self.spawn_interval,
                round(self.get_average_wait(), 2),
                round(self.get_average_queue(), 2),
                self.total_vehicles_passed
            ])
    def update(self):
        intersection_clear = not any(
            self.is_inside_intersection(vehicle)
            for vehicle in self.vehicles
        )
        horizontal_queue = (
            self.get_queue_count("left")
            + self.get_queue_count("right")
        )
        vertical_queue = (
            self.get_queue_count("up")
            + self.get_queue_count("down")
    )
        self.traffic_light.update(
            intersection_clear,
            horizontal_queue,
            vertical_queue
        )        
        self.total_queue_sum += self.get_total_queue()
        self.queue_samples += 1
        for vehicle in self.vehicles:
            gap = self.get_gap_ahead(vehicle)
            if not vehicle.counted and not self.is_inside_intersection(vehicle):
                if vehicle.direction == "right" and vehicle.x >= 475:
                    vehicle.counted = True
                    self.total_vehicles_passed += 1
                elif vehicle.direction == "left" and vehicle.x + vehicle.width <= 325:
                    vehicle.counted = True
                    self.total_vehicles_passed += 1
                elif vehicle.direction == "down" and vehicle.y >= 375:
                    vehicle.counted = True
                    self.total_vehicles_passed += 1
                elif vehicle.direction == "up" and vehicle.y + vehicle.height <= 225:
                    vehicle.counted = True
                    self.total_vehicles_passed += 1
            if gap is None or gap >= vehicle.safe_distance:
                speed = vehicle.max_speed
            elif gap <= 0:
                speed = 0
            else:
                speed = max(
                    0,
                    vehicle.max_speed * gap / vehicle.safe_distance
                )

            signal_gap = self.get_signal_gap(vehicle)

            if signal_gap is not None:
                speed = min(speed, signal_gap)

            vehicle.speed = speed
            if vehicle.speed <= 0.5:
                vehicle.waiting_frames += 1
            vehicle.move()


        self.spawn_timer += 1

        if self.spawn_timer >= self.spawn_interval:
            self.spawn_vehicle()
            self.spawn_timer = 0

    def draw(self, screen):
        pygame.draw.rect(screen, (50, 50, 50), (0, 225, 800, 150))
        pygame.draw.rect(screen, (50, 50, 50), (325, 0, 150, 600))
        pygame.draw.line(screen, (255, 255, 255), (320, 245), (320, 285), 4)
        pygame.draw.line(screen, (255, 255, 255), (480, 295), (480, 335), 4)
        pygame.draw.line(screen, (255, 255, 255), (325, 220), (375, 220), 4)
        pygame.draw.line(screen, (255, 255, 255), (425, 380), (465, 380), 4)
        for x in range(0, 800, 40):
            if x < 325 or x > 475:
                pygame.draw.rect(screen, (255, 255, 255), (x, 298, 20, 4))
        for y in range(0, 600, 40):
            if y < 225 or y > 375:
                pygame.draw.rect(screen, (255, 255, 255), (398, y, 4, 20))
        for vehicle in self.vehicles:
            vehicle.draw(screen)
        self.traffic_light.draw(screen)
        directions = ["left", "right", "up", "down"]
        for i, direction in enumerate(directions):
            count = self.get_queue_count(direction)
            text = self.font.render(
                f"{direction.capitalize()} Queue: {count}",
                True,
                (255, 255, 255)
            )
            screen.blit(text, (10, 5 + i * 23))
        mode_text = self.font.render(
            f"Mode: {self.traffic_light.mode.upper()}",
            True, (255, 255, 255)
        )
        screen.blit(mode_text, (10, 97))
        wait_text = self.font.render(
            f"Average Wait: {self.get_average_wait():.2f}s",
            True, (255, 255, 255)
        )
        screen.blit(wait_text, (10, 120))
        queue_text = self.font.render(
            f"Total Queue: {self.get_total_queue()}",
            True, (255, 255, 255)
        )
        screen.blit(queue_text, (10, 143))
        passed_text = self.font.render(
            f"Vehicles Passed: {self.total_vehicles_passed}",
            True, (255, 255, 255)
        )
        screen.blit(passed_text, (10, 166))
        avg_queue_text = self.font.render(
            f"Average Queue: {self.get_average_queue():.1f}",
            True, (255, 255, 255)
            )
        screen.blit(avg_queue_text, (10, 189))
class TrafficLight:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.phase = "horizontal_green"
        self.timer = 0
        self.mode = "adaptive"
        self.phase_durations = {
            "horizontal_green": 180,
            "horizontal_yellow": 60,
            "all_red_after_horizontal": 30,
            "vertical_green": 180,
            "vertical_yellow": 60,
            "all_red_after_vertical": 30
        }

    def update(self, intersection_clear, horizontal_queue, vertical_queue):
        if self.timer == 0:
            if self.mode == "adaptive":
                if self.phase == "horizontal_green":
                    self.phase_durations["horizontal_green"] = max(
                        180, min(horizontal_queue * 60, 600)
                    )
        elif self.phase == "vertical_green":
            self.phase_durations["vertical_green"] = max(
                180, min(vertical_queue * 60, 600)
            )
        elif self.mode == "static":
            self.phase_durations["horizontal_green"] = 180
            self.phase_durations["vertical_green"] = 180
        self.timer += 1
        if self.timer >= self.phase_durations[self.phase]:
            if self.phase in [
                "all_red_after_horizontal",
                "all_red_after_vertical"
            ]:
                if not intersection_clear:
                    return
            phases = [
                "horizontal_green",
                "horizontal_yellow",
                "all_red_after_horizontal",
                "vertical_green",
                "vertical_yellow",
                "all_red_after_vertical"
            ]

            current = phases.index(self.phase)
            self.phase = phases[(current + 1) % len(phases)]
            self.timer = 0
    def get_state(self, direction):
        if direction in ["left", "right"]:
            if self.phase == "horizontal_green":
                return "green"
            elif self.phase == "horizontal_yellow":
                return "yellow"
            return "red"

        else:
            if self.phase == "vertical_green":
                return "green"
            elif self.phase == "vertical_yellow":
                return "yellow"
            return "red"

    def draw_signal(self, screen, x, y, state):
        pygame.draw.rect(screen, (30, 30, 30), (x, y, 30, 70))

        red = (255, 0, 0) if state == "red" else (80, 0, 0)
        yellow = (255, 255, 0) if state == "yellow" else (80, 80, 0)
        green = (0, 255, 0) if state == "green" else (0, 80, 0)

        pygame.draw.circle(screen, red, (x + 15, y + 12), 8)
        pygame.draw.circle(screen, yellow, (x + 15, y + 35), 8)
        pygame.draw.circle(screen, green, (x + 15, y + 58), 8)

    def draw(self, screen):
        self.draw_signal(
            screen, self.x, self.y,
            self.get_state("right")
        )

        self.draw_signal(
            screen, self.x - 240, self.y,
            self.get_state("up")
        )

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

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s:
                traffic_light.mode = "static"
            elif event.key == pygame.K_a:
                traffic_light.mode = "adaptive"
            elif event.key == pygame.K_1:
                intersection.spawn_interval = 180
                print("Low Traffic")
            elif event.key == pygame.K_2:
                intersection.spawn_interval = 90
                print("Medium Traffic")
            elif event.key == pygame.K_3:
                intersection.spawn_interval = 45
                print("High Traffic")
            if event.key == pygame.K_e:
                intersection.save_results()
                print("Results saved!")
    screen.fill((0, 0, 0))
    intersection.update()
    intersection.draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
