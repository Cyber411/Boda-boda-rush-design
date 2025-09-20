import pygame
import math
import random
import time

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Boda-Boda Rush - Kampala Traffic Simulator")

# Colors (Enhanced Ugandan palette)
YELLOW = (255, 215, 0)      # Matatu yellow
RED = (220, 20, 60)         # Boda red
GREEN = (34, 139, 34)       # Traffic light green
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
BLUE = (30, 144, 255)
ORANGE = (255, 165, 0)
DARK_GRAY = (64, 64, 64)
BROWN = (139, 69, 19)
PURPLE = (128, 0, 128)
ROAD_COLOR = (80, 80, 80)
GRASS_GREEN = (107, 142, 35)

# Fonts
font_large = pygame.font.Font(None, 42)
font_medium = pygame.font.Font(None, 28)
font_small = pygame.font.Font(None, 20)
font_tiny = pygame.font.Font(None, 16)

class Vehicle:
    def __init__(self, x, y, vehicle_type, speed=0):
        self.x = x
        self.y = y
        self.type = vehicle_type
        self.speed = speed
        self.direction = random.uniform(0, 2 * math.pi)
        self.target_x = x + random.randint(-100, 100)
        self.target_y = y + random.randint(-50, 50)
        
    def update(self):
        # Simple AI movement towards target
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 5:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
        else:
            # Choose new target
            self.target_x = self.x + random.randint(-150, 150)
            self.target_y = self.y + random.randint(-80, 80)
            # Keep targets on road
            self.target_y = max(200, min(600, self.target_y))

class BodaBoda:
    def __init__(self, x, y, is_player=False):
        self.x = x
        self.y = y
        self.speed = 0
        self.max_speed = 80
        self.direction = 0
        self.is_player = is_player
        self.helmet_color = random.choice([RED, BLUE, GREEN, YELLOW, PURPLE])
        self.bike_color = RED if is_player else random.choice([RED, BLACK, BLUE])
        
    def update(self, keys_pressed=None):
        if self.is_player and keys_pressed:
            # Player controls
            if keys_pressed[pygame.K_UP] or keys_pressed[pygame.K_w]:
                self.speed = min(self.max_speed, self.speed + 2)
            if keys_pressed[pygame.K_DOWN] or keys_pressed[pygame.K_s]:
                self.speed = max(0, self.speed - 3)
            if keys_pressed[pygame.K_LEFT] or keys_pressed[pygame.K_a]:
                self.direction -= 0.1
            if keys_pressed[pygame.K_RIGHT] or keys_pressed[pygame.K_d]:
                self.direction += 0.1
                
            # Move based on direction and speed
            self.x += math.cos(self.direction) * (self.speed / 10)
            self.y += math.sin(self.direction) * (self.speed / 10)
            
            # Keep player on screen
            self.x = max(50, min(SCREEN_WIDTH - 50, self.x))
            self.y = max(200, min(600, self.y))
            
            # Natural speed decay
            self.speed = max(0, self.speed - 0.5)
        else:
            # AI boda movement
            self.x += random.uniform(-1, 1)
            self.y += random.uniform(-0.5, 0.5)
            self.speed = random.randint(20, 50)

class TrafficLight:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = random.choice(['red', 'yellow', 'green'])
        self.timer = random.randint(30, 120)
        
    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            states = ['red', 'yellow', 'green']
            current_index = states.index(self.state)
            self.state = states[(current_index + 1) % 3]
            if self.state == 'red':
                self.timer = 90
            elif self.state == 'yellow':
                self.timer = 20
            else:  # green
                self.timer = 70

class BodaRushGame:
    def __init__(self):
        # Game state
        self.time_remaining = 180  # 3 minutes
        self.score = 0
        self.delivery_progress = 0.0
        self.violations = 0
        self.accidents = 0
        self.deliveries_completed = 0
        
        # Create player boda
        self.player = BodaBoda(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 200, is_player=True)
        
        # Create traffic
        self.vehicles = self.generate_traffic()
        self.boda_bodas = self.generate_boda_bodas()
        self.traffic_lights = [
            TrafficLight(200, 250),
            TrafficLight(600, 300),
            TrafficLight(900, 350)
        ]
        
        # Delivery points
        self.delivery_points = [
            {"x": 150, "y": 280, "name": "Nakasero Market", "active": True},
            {"x": 800, "y": 320, "name": "Clock Tower", "active": False},
            {"x": 400, "y": 450, "name": "Taxi Park", "active": False}
        ]
        self.current_delivery = 0
        
        # Game timing
        self.last_update = time.time()
        
    def generate_traffic(self):
        """Generate various traffic vehicles"""
        vehicles = []
        # Matatus
        for _ in range(12):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(250, 550)
            vehicles.append(Vehicle(x, y, 'matatu', random.uniform(1, 2)))
        
        # Regular cars
        for _ in range(15):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(250, 550)
            vehicles.append(Vehicle(x, y, 'car', random.uniform(0.8, 1.5)))
            
        # Trucks
        for _ in range(5):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(250, 550)
            vehicles.append(Vehicle(x, y, 'truck', random.uniform(0.5, 1.0)))
            
        return vehicles
    
    def generate_boda_bodas(self):
        """Generate AI boda-bodas"""
        bodas = []
        for _ in range(8):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(250, 550)
            bodas.append(BodaBoda(x, y, is_player=False))
        return bodas
    
    def draw_road_network(self):
        """Draw enhanced road system"""
        # Background grass
        screen.fill(GRASS_GREEN)
        
        # Main horizontal roads
        for y in [280, 380, 480]:
            pygame.draw.rect(screen, ROAD_COLOR, (0, y-40, SCREEN_WIDTH, 80))
            # Lane markings
            for x in range(0, SCREEN_WIDTH, 60):
                if x % 120 == 0:  # Dashed lines
                    pygame.draw.rect(screen, WHITE, (x, y-3, 40, 6))
        
        # Vertical connecting roads
        for x in [200, 500, 800]:
            pygame.draw.rect(screen, ROAD_COLOR, (x-30, 200, 60, 400))
        
        # Intersections
        intersections = [(200, 280), (200, 380), (500, 280), (500, 380), (800, 380)]
        for ix, iy in intersections:
            pygame.draw.rect(screen, ROAD_COLOR, (ix-40, iy-40, 80, 80))
        
        # Potholes (hazards)
        potholes = [(320, 290), (650, 390), (450, 470), (750, 290)]
        for px, py in potholes:
            pygame.draw.circle(screen, BLACK, (px, py), 15)
            pygame.draw.circle(screen, DARK_GRAY, (px, py), 12)
    
    def draw_landmarks(self):
        """Draw Kampala landmarks"""
        # Clock Tower
        pygame.draw.rect(screen, BROWN, (75, 120, 30, 100))
        pygame.draw.circle(screen, WHITE, (90, 150), 20)
        pygame.draw.lines(screen, BLACK, False, [(90, 140), (90, 150), (95, 155)], 3)
        
        # Parliament
        pygame.draw.rect(screen, GRAY, (950, 100, 120, 60))
        pygame.draw.polygon(screen, RED, [(950, 100), (1010, 70), (1070, 100)])
        
        # Nakasero Market
        for i in range(3):
            pygame.draw.rect(screen, (160, 82, 45), (130 + i*25, 200, 20, 25))
            pygame.draw.polygon(screen, RED, [(130 + i*25, 200), (140 + i*25, 185), (150 + i*25, 200)])
        
        # Taxi Park
        pygame.draw.rect(screen, YELLOW, (350, 520, 100, 40))
        text = font_small.render("TAXI PARK", True, BLACK)
        screen.blit(text, (360, 530))
        
        # Makerere (simplified)
        pygame.draw.rect(screen, (139, 0, 0), (20, 600, 80, 40))
        text = font_tiny.render("MAKERERE", True, WHITE)
        screen.blit(text, (25, 615))
    
    def draw_vehicle(self, vehicle):
        """Draw different types of vehicles"""
        x, y = int(vehicle.x), int(vehicle.y)
        
        if vehicle.type == 'matatu':
            # Yellow matatu with route number
            pygame.draw.rect(screen, YELLOW, (x-30, y-15, 60, 30))
            pygame.draw.rect(screen, BLACK, (x-25, y-10, 50, 20))
            # Route number
            route = font_small.render(str(random.randint(1, 99)), True, WHITE)
            screen.blit(route, (x-10, y-5))
            # Wheels
            pygame.draw.circle(screen, BLACK, (x-20, y+15), 8)
            pygame.draw.circle(screen, BLACK, (x+20, y+15), 8)
            
        elif vehicle.type == 'car':
            color = random.choice([BLUE, WHITE, BLACK, GRAY])
            pygame.draw.rect(screen, color, (x-20, y-10, 40, 20))
            pygame.draw.circle(screen, BLACK, (x-15, y+10), 6)
            pygame.draw.circle(screen, BLACK, (x+15, y+10), 6)
            
        elif vehicle.type == 'truck':
            pygame.draw.rect(screen, (105, 105, 105), (x-35, y-15, 70, 30))
            pygame.draw.circle(screen, BLACK, (x-25, y+15), 10)
            pygame.draw.circle(screen, BLACK, (x+25, y+15), 10)
    
    def draw_boda_boda(self, boda):
        """Draw detailed boda-boda"""
        x, y = int(boda.x), int(boda.y)
        
        # Motorcycle shadow
        pygame.draw.ellipse(screen, (0, 0, 0, 50), (x-20, y+10, 40, 15))
        
        # Motorcycle body
        pygame.draw.ellipse(screen, boda.bike_color, (x-15, y-8, 30, 16))
        
        # Wheels with spokes
        for wheel_x in [x-12, x+12]:
            pygame.draw.circle(screen, BLACK, (wheel_x, y+8), 10)
            pygame.draw.circle(screen, GRAY, (wheel_x, y+8), 7)
            # Spokes
            for angle in range(0, 360, 60):
                end_x = wheel_x + 5 * math.cos(math.radians(angle))
                end_y = y+8 + 5 * math.sin(math.radians(angle))
                pygame.draw.line(screen, WHITE, (wheel_x, y+8), (end_x, end_y), 1)
        
        # Rider
        pygame.draw.circle(screen, BROWN, (x, y-18), 8)  # Head
        pygame.draw.circle(screen, boda.helmet_color, (x, y-18), 9, 2)  # Helmet
        pygame.draw.rect(screen, BLUE, (x-6, y-12, 12, 15))  # Body
        
        # Speed trail effect for player
        if boda.is_player and boda.speed > 30:
            for i in range(3):
                trail_x = x - math.cos(boda.direction) * (i+1) * 5
                trail_y = y - math.sin(boda.direction) * (i+1) * 5
                alpha = 100 - i * 30
                pygame.draw.circle(screen, (*RED, alpha), (int(trail_x), int(trail_y)), 3)
    
    def draw_traffic_lights(self):
        """Draw traffic lights"""
        for light in self.traffic_lights:
            x, y = light.x, light.y
            
            # Post
            pygame.draw.rect(screen, DARK_GRAY, (x-5, y, 10, 80))
            
            # Light box
            pygame.draw.rect(screen, BLACK, (x-15, y-30, 30, 50))
            
            # Lights
            colors = {'red': RED, 'yellow': ORANGE, 'green': GREEN}
            states = ['red', 'yellow', 'green']
            
            for i, state in enumerate(states):
                light_y = y - 20 + i * 15
                if light.state == state:
                    pygame.draw.circle(screen, colors[state], (x, light_y), 6)
                else:
                    pygame.draw.circle(screen, DARK_GRAY, (x, light_y), 6)
    
    def draw_delivery_points(self):
        """Draw delivery pickup/dropoff points"""
        for i, point in enumerate(self.delivery_points):
            x, y = point["x"], point["y"]
            
            if point["active"]:
                # Active delivery point (pulsing)
                pulse = int(abs(math.sin(time.time() * 3)) * 15) + 10
                pygame.draw.circle(screen, GREEN, (x, y), pulse, 3)
                pygame.draw.circle(screen, WHITE, (x, y), 8)
                text = font_small.render("PICKUP", True, GREEN)
                screen.blit(text, (x-25, y-35))
            elif i == self.current_delivery:
                # Current target
                pygame.draw.circle(screen, ORANGE, (x, y), 15, 3)
                pygame.draw.circle(screen, WHITE, (x, y), 8)
                text = font_small.render("DELIVER", True, ORANGE)
                screen.blit(text, (x-30, y-35))
            else:
                # Future delivery
                pygame.draw.circle(screen, GRAY, (x, y), 8, 2)
            
            # Location name
            name_text = font_tiny.render(point["name"], True, WHITE)
            screen.blit(name_text, (x-40, y+20))
    
    def draw_hud(self):
        """Enhanced HUD with more information"""
        # Top HUD background with transparency
        hud_surface = pygame.Surface((SCREEN_WIDTH, 100))
        hud_surface.set_alpha(200)
        hud_surface.fill(BLACK)
        screen.blit(hud_surface, (0, 0))
        
        # Time with urgency color
        time_color = RED if self.time_remaining < 60 else ORANGE if self.time_remaining < 120 else WHITE
        time_text = font_large.render(f"Time: {self.time_remaining//60}:{self.time_remaining%60:02d}", True, time_color)
        screen.blit(time_text, (20, 20))
        
        # Speed with color coding
        speed_color = GREEN if self.player.speed < 40 else ORANGE if self.player.speed < 60 else RED
        speed_text = font_large.render(f"Speed: {int(self.player.speed)} km/h", True, speed_color)
        screen.blit(speed_text, (250, 20))
        
        # Score and stats
        score_text = font_large.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH - 200, 20))
        
        # Delivery progress
        delivery_text = font_medium.render(f"Deliveries: {self.deliveries_completed}/3", True, WHITE)
        screen.blit(delivery_text, (20, 60))
        
        # Violations
        violations_color = RED if self.violations > 5 else ORANGE if self.violations > 2 else GREEN
        violations_text = font_medium.render(f"Violations: {self.violations}", True, violations_color)
        screen.blit(violations_text, (250, 60))
        
        # Safety message
        if self.player.speed > 60:
            warning = font_medium.render("SLOW DOWN!", True, RED)
            screen.blit(warning, (500, 60))
        elif self.violations == 0:
            safe = font_medium.render("SAFE DRIVING!", True, GREEN)
            screen.blit(safe, (500, 60))
    
    def draw_mini_map(self):
        """Enhanced mini-map"""
        map_size = 200
        map_rect = pygame.Rect(SCREEN_WIDTH - map_size - 20, SCREEN_HEIGHT - map_size - 20, map_size, map_size)
        
        # Map background
        pygame.draw.rect(screen, (0, 0, 0, 180), map_rect)
        pygame.draw.rect(screen, WHITE, map_rect, 2)
        
        # Scale factor
        scale_x = map_size / SCREEN_WIDTH
        scale_y = map_size / SCREEN_HEIGHT
        
        # Draw roads on minimap
        pygame.draw.rect(screen, DARK_GRAY, 
                        (map_rect.x, map_rect.y + 50, map_size, 20))
        pygame.draw.rect(screen, DARK_GRAY, 
                        (map_rect.x, map_rect.y + 100, map_size, 20))
        
        # Draw delivery points on minimap
        for i, point in enumerate(self.delivery_points):
            mini_x = map_rect.x + point["x"] * scale_x
            mini_y = map_rect.y + point["y"] * scale_y
            
            color = GREEN if point["active"] else ORANGE if i == self.current_delivery else GRAY
            pygame.draw.circle(screen, color, (int(mini_x), int(mini_y)), 4)
        
        # Draw player on minimap
        player_mini_x = map_rect.x + self.player.x * scale_x
        player_mini_y = map_rect.y + self.player.y * scale_y
        pygame.draw.circle(screen, RED, (int(player_mini_x), int(player_mini_y)), 3)
        
        # Map title
        title = font_small.render("MAP", True, WHITE)
        screen.blit(title, (map_rect.x + 5, map_rect.y + 5))
    
    def check_collisions(self):
        """Check for collisions and violations"""
        player_rect = pygame.Rect(self.player.x - 15, self.player.y - 15, 30, 30)
        
        # Check vehicle collisions
        for vehicle in self.vehicles:
            vehicle_rect = pygame.Rect(vehicle.x - 20, vehicle.y - 15, 40, 30)
            if player_rect.colliderect(vehicle_rect):
                self.accidents += 1
                self.score -= 50
                # Push player away
                self.player.x += random.randint(-20, 20)
                self.player.y += random.randint(-20, 20)
        
        # Check delivery points
        for point in self.delivery_points:
            distance = math.sqrt((self.player.x - point["x"])**2 + (self.player.y - point["y"])**2)
            if distance < 30 and point["active"]:
                point["active"] = False
                self.score += 100
                self.deliveries_completed += 1
                # Activate next delivery point
                if self.current_delivery < len(self.delivery_points) - 1:
                    self.current_delivery += 1
        
        # Speed violations
        if self.player.speed > 65:
            self.violations += 1
            self.score -= 5
    
    def update_game_state(self, keys_pressed):
        """Update all game elements"""
        current_time = time.time()
        dt = current_time - self.last_update
        self.last_update = current_time
        
        # Update timer
        self.time_remaining = max(0, self.time_remaining - 1)
        
        # Update player
        self.player.update(keys_pressed)
        
        # Update traffic
        for vehicle in self.vehicles:
            vehicle.update()
        
        # Update AI boda-bodas
        for boda in self.boda_bodas:
            boda.update()
        
        # Update traffic lights
        for light in self.traffic_lights:
            light.update()
        
        # Check collisions
        self.check_collisions()
        
        # Update score based on safe driving
        if self.player.speed > 0 and self.player.speed < 50:
            self.score += 1
    
    def draw_controls_help(self):
        """Draw control instructions"""
        help_text = [
            "Controls: W/↑ Accelerate, S/↓ Brake, A/← D/→ Steer",
            "Mission: Pick up and deliver packages safely!",
            "Avoid accidents, obey speed limits, complete deliveries"
        ]
        
        for i, text in enumerate(help_text):
            rendered = font_tiny.render(text, True, WHITE)
            screen.blit(rendered, (10, SCREEN_HEIGHT - 60 + i * 15))

def main():
    clock = pygame.time.Clock()
    game = BodaRushGame()
    running = True
    frame_count = 0
    
    while running:
        frame_count += 1
        keys_pressed = pygame.key.get_pressed()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:  # Restart
                    game = BodaRushGame()
        
        # Update game state
        if frame_count % 60 == 0:  # Update timer every second
            game.update_game_state(keys_pressed)
        else:
            game.player.update(keys_pressed)
            game.check_collisions()
        
        # Draw everything
        game.draw_road_network()
        game.draw_landmarks()
        
        # Draw vehicles
        for vehicle in game.vehicles:
            game.draw_vehicle(vehicle)
        
        # Draw all boda-bodas
        for boda in game.boda_bodas:
            game.draw_boda_boda(boda)
        
        # Draw player boda (on top)
        game.draw_boda_boda(game.player)
        
        game.draw_traffic_lights()
        game.draw_delivery_points()
        game.draw_hud()
        game.draw_mini_map()
        game.draw_controls_help()
        
        # Game over check
        if game.time_remaining <= 0:
            game_over_text = font_large.render(f"GAME OVER! Final Score: {game.score}", True, RED)
            screen.blit(game_over_text, (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2))
            restart_text = font_medium.render("Press R to restart, ESC to quit", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 40))
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    pygame.quit()

if __name__ == "__main__":
    main()