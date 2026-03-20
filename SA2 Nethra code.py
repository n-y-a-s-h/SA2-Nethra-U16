import pygame
import random
import os

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
CAR_WIDTH = 50
CAR_HEIGHT = 80
OBSTACLE_WIDTH = 50
OBSTACLE_HEIGHT = 50
FPS = 60

# --- Classes ---

class Car:
    def __init__(self):
        self.width = CAR_WIDTH
        self.height = CAR_HEIGHT
        self.reset()

    def reset(self):
        self.x = (SCREEN_WIDTH // 2) - (self.width // 2)
        self.y = SCREEN_HEIGHT - self.height - 20
        self.speed = 7

    def move(self, keys):
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.x += self.speed
        
        # Clamping logic from our design
        if self.x < 0:
            self.x = 0
        elif self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width

    def draw(self, screen):
        pygame.draw.rect(screen, (0, 255, 0), (self.x, self.y, self.width, self.height))

    def get_bounds(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Obstacle:
    def __init__(self, speed):
        self.width = OBSTACLE_WIDTH
        self.height = OBSTACLE_HEIGHT
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = speed

    def update(self):
        self.y += self.speed

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 0, 0), (self.x, self.y, self.width, self.height))

    def is_out_of_bounds(self):
        return self.y > SCREEN_HEIGHT

    def get_bounds(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class GameManager:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("2D Car Obstacle Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.high_score_file = "highscore.txt"
        self.best_time = self.load_high_score()
        self.reset_game()

    def load_high_score(self):
        if os.path.exists(self.high_score_file):
            with open(self.high_score_file, "r") as f:
                try:
                    return float(f.read())
                except:
                    return 0.0
        return 0.0

    def save_high_score(self):
        if self.current_time > self.best_time:
            with open(self.high_score_file, "w") as f:
                f.write(str(round(self.current_time, 2)))

    def reset_game(self):
        self.car = Car()
        self.obstacles = []
        self.lives = 3
        self.start_ticks = pygame.time.get_ticks()
        self.last_speed_increase = 0
        self.base_obstacle_speed = 5.0
        self.spawn_timer = 0
        self.game_running = True

    def run(self):
        while True:
            if self.game_running:
                self.handle_events()
                self.update()
                self.draw()
            else:
                self.handle_game_over()
            
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_high_score()
                pygame.quit()
                exit()

    def update(self):
        keys = pygame.key.get_pressed()
        self.car.move(keys)

        # Calculate time
        self.current_time = (pygame.time.get_ticks() - self.start_ticks) / 1000
        
        # Difficulty scaling: Increase speed by 5% every 5 seconds
        intervals_passed = int(self.current_time // 5)
        if intervals_passed > self.last_speed_increase:
            self.base_obstacle_speed *= 1.05
            self.last_speed_increase = intervals_passed

        # Spawn obstacles
        self.spawn_timer += 1
        if self.spawn_timer > 40: # Roughly every 0.6 seconds
            self.obstacles.append(Obstacle(self.base_obstacle_speed))
            self.spawn_timer = 0

        # Update and check obstacles
        for obs in self.obstacles[:]:
            obs.update()
            
            # AABB Collision check
            if self.car.get_bounds().colliderect(obs.get_bounds()):
                self.lives -= 1
                self.obstacles.remove(obs)
                if self.lives <= 0:
                    self.save_high_score()
                    self.game_running = False

            elif obs.is_out_of_bounds():
                self.obstacles.remove(obs)

    def draw(self):
        self.screen.fill((30, 30, 30)) # Dark grey road
        self.car.draw(self.screen)
        for obs in self.obstacles:
            obs.draw(self.screen)

        # UI
        time_text = self.font.render(f"Time: {round(self.current_time, 1)}s", True, (255, 255, 255))
        lives_text = self.font.render(f"Lives: {self.lives}", True, (255, 255, 255))
        best_text = self.font.render(f"Best: {self.best_time}s", True, (255, 255, 0))
        
        self.screen.blit(time_text, (10, 10))
        self.screen.blit(lives_text, (10, 40))
        self.screen.blit(best_text, (SCREEN_WIDTH - 150, 10))
        
        pygame.display.flip()

    def handle_game_over(self):
        self.screen.fill((0, 0, 0))
        msg = self.font.render("GAME OVER! Press R to Restart or Q to Quit", True, (255, 0, 0))
        self.screen.blit(msg, (SCREEN_WIDTH // 4, SCREEN_HEIGHT // 2))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.best_time = self.load_high_score()
                    self.reset_game()
                if event.key == pygame.K_q:
                    pygame.quit()
                    exit()

if __name__ == "__main__":
    game = GameManager()
    game.run()


