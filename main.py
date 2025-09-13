import pygame
import random

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Player properties
PLAYER_SPEED = 5
PLAYER_START_X = 100
PLAYER_START_Y = 300

# Bullet properties
BULLET_SPEED = 10
MAX_BULLETS = 5

# Enemy properties
ENEMY_SPEED = 3
ENEMY_SPAWN_RATE = 60 # Lower is faster, corresponds to frames
ENEMY_SPAWN_RANDOMNESS = 18 # 0.3 seconds * 60 FPS

# --- Classes ---

class Player(pygame.sprite.Sprite):
    """Represents the player's spaceship."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 30))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.x = PLAYER_START_X
        self.rect.y = PLAYER_START_Y

    def update(self):
        """Update player position based on key presses."""
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            self.rect.x += PLAYER_SPEED
        if keys[pygame.K_UP]:
            self.rect.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN]:
            self.rect.y += PLAYER_SPEED

        # Keep player on screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

    def shoot(self, all_sprites, bullets):
        """Create a new bullet."""
        if len(bullets) < MAX_BULLETS:
            bullet = Bullet(self.rect.right, self.rect.centery)
            all_sprites.add(bullet)
            bullets.add(bullet)

class Bullet(pygame.sprite.Sprite):
    """Represents a bullet fired by the player."""
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((10, 5))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def update(self):
        """Move the bullet to the right."""
        self.rect.x += BULLET_SPEED
        if self.rect.left > SCREEN_WIDTH:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    """Represents an enemy ship."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH
        self.rect.y = random.randrange(0, SCREEN_HEIGHT - self.rect.height)
        self.vy = random.choice([-1, 1]) * random.uniform(0.5, 2)


    def update(self):
        """Move the enemy left and vertically."""
        self.rect.x -= ENEMY_SPEED
        self.rect.y += self.vy

        # Reverse vertical direction if hitting top/bottom
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT:
            self.vy *= -1

        if self.rect.right < 0:
            self.kill()

class Star:
    """Represents a star in the background."""
    def __init__(self):
        self.x = random.randrange(0, SCREEN_WIDTH)
        self.y = random.randrange(0, SCREEN_HEIGHT)
        self.speed = random.uniform(0.5, 2)
        self.size = random.randint(1, 3)

    def update(self):
        """Move the star to the left."""
        self.x -= self.speed
        if self.x < 0:
            self.x = SCREEN_WIDTH
            self.y = random.randrange(0, SCREEN_HEIGHT)

    def draw(self, screen):
        """Draw the star."""
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.size, self.size))


def main():
    """Main game function."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Shooting Game")
    clock = pygame.time.Clock()

    # --- Sprite Groups ---
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    bullets = pygame.sprite.Group()

    # --- Create Game Objects ---
    player = Player()
    all_sprites.add(player)

    stars = [Star() for _ in range(200)]

    # --- Timers ---
    enemy_spawn_timer = 0
    next_enemy_spawn = ENEMY_SPAWN_RATE + random.randint(-ENEMY_SPAWN_RANDOMNESS, ENEMY_SPAWN_RANDOMNESS)


    # --- Game Loop ---
    running = True
    while running:
        # Keep loop running at the right speed
        clock.tick(FPS)

        # --- Process input (events) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.shoot(all_sprites, bullets)

        # --- Update ---
        all_sprites.update()

        # Spawn enemies
        enemy_spawn_timer += 1
        if enemy_spawn_timer > next_enemy_spawn:
            enemy = Enemy()
            all_sprites.add(enemy)
            enemies.add(enemy)
            enemy_spawn_timer = 0
            next_enemy_spawn = ENEMY_SPAWN_RATE + random.randint(-ENEMY_SPAWN_RANDOMNESS, ENEMY_SPAWN_RANDOMNESS)


        # Check for bullet-enemy collisions
        hits = pygame.sprite.groupcollide(enemies, bullets, True, True)

        # Check for player-enemy collisions
        hits = pygame.sprite.spritecollide(player, enemies, False)
        if hits:
            running = False # Game Over

        # --- Draw / render ---
        screen.fill(BLACK)

        # Draw stars
        for star in stars:
            star.update()
            star.draw(screen)

        all_sprites.draw(screen)

        # *after* drawing everything, flip the display
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()