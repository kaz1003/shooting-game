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
YELLOW = (255, 255, 0) # For items
PURPLE = (128, 0, 128) # For boss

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

# Item properties
ITEM_SPEED = 2
ITEM_DROP_CHANCE = 0.2 # 20% chance to drop an item

# Item Types
POWER_UP = 1
SHIELD = 2

# Boss properties
BOSS_HEALTH = 100
BOSS_SPEED = 2
BOSS_SPAWN_COUNT = 10 # Number of enemies to defeat before boss spawns

# Game States
PLAYING = 0
BOSS_FIGHT = 1
GAME_OVER = 2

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
        self.fire_rate_boost = 1 # 1 means normal fire rate
        self.shield_active = False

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
        # Adjust max bullets based on fire_rate_boost (simple implementation)
        current_max_bullets = MAX_BULLETS * self.fire_rate_boost
        if len(bullets) < current_max_bullets:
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

class Item(pygame.sprite.Sprite):
    """Represents an item dropped by an enemy."""
    def __init__(self, x, y, item_type):
        super().__init__()
        self.item_type = item_type
        self.image = pygame.Surface((20, 20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

    def update(self):
        """Move the item downwards."""
        self.rect.y += ITEM_SPEED
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

    def apply_effect(self, player):
        """Apply the item's effect to the player."""
        if self.item_type == POWER_UP:
            player.fire_rate_boost = 2 # Double fire rate
            print("Power-up collected! Fire rate doubled!")
        elif self.item_type == SHIELD:
            player.shield_active = True
            player.image.fill(BLUE) # Change player color to indicate shield
            print("Shield collected! Player is protected!")

class Boss(pygame.sprite.Sprite):
    """Represents the boss enemy."""
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((100, 100))
        self.image.fill(PURPLE)
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH - self.rect.width - 50
        self.rect.y = SCREEN_HEIGHT // 2 - self.rect.height // 2
        self.health = BOSS_HEALTH
        self.vy = BOSS_SPEED

    def update(self):
        """Move the boss vertically."""
        self.rect.y += self.vy
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT:
            self.vy *= -1

    def draw_health_bar(self, screen):
        """Draw the boss's health bar."""
        if self.health > 0:
            bar_width = self.rect.width
            bar_height = 10
            fill = (self.health / BOSS_HEALTH) * bar_width
            outline_rect = pygame.Rect(self.rect.x, self.rect.y - bar_height - 5, bar_width, bar_height)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y - bar_height - 5, fill, bar_height)
            pygame.draw.rect(screen, GREEN, fill_rect)
            pygame.draw.rect(screen, WHITE, outline_rect, 2)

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
    items = pygame.sprite.Group()
    boss_group = pygame.sprite.Group() # New group for boss

    # --- Create Game Objects ---
    player = Player()
    all_sprites.add(player)

    stars = [Star() for _ in range(200)]

    # --- Game State ---
    game_state = PLAYING
    enemies_defeated_count = 0
    boss = None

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

        if game_state == PLAYING:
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
            for enemy_hit_list in hits.values():
                for enemy_hit in enemy_hit_list:
                    enemies_defeated_count += 1
                    # Randomly drop an item
                    if random.random() < ITEM_DROP_CHANCE:
                        item_type = random.choice([POWER_UP, SHIELD])
                        item = Item(enemy_hit.rect.centerx, enemy_hit.rect.centery, item_type)
                        all_sprites.add(item)
                        items.add(item)

            # Check for boss spawn condition
            if enemies_defeated_count >= BOSS_SPAWN_COUNT:
                game_state = BOSS_FIGHT
                boss = Boss()
                all_sprites.add(boss)
                boss_group.add(boss)
                print("BOSS SPAWNED!")

        elif game_state == BOSS_FIGHT:
            # Check for bullet-boss collisions
            if boss:
                hits = pygame.sprite.spritecollide(boss, bullets, True)
                for bullet_hit in hits:
                    boss.health -= 10 # Reduce boss health
                    print(f"Boss health: {boss.health}")
                    if boss.health <= 0:
                        boss.kill()
                        boss = None
                        game_state = GAME_OVER # Or transition to next level
                        print("BOSS DEFEATED! Game Over (for now).")
                        running = False

        # Check for player-item collisions
        items_collected = pygame.sprite.spritecollide(player, items, True)
        for item in items_collected:
            item.apply_effect(player)

        # Check for player-enemy collisions (only in PLAYING state)
        if game_state == PLAYING:
            hits = pygame.sprite.spritecollide(player, enemies, False)
            if hits:
                if player.shield_active:
                    player.shield_active = False
                    player.image.fill(GREEN) # Revert player color
                    for enemy_hit in hits:
                        enemy_hit.kill() # Destroy enemy that hit the shielded player
                else:
                    running = False # Game Over
        elif game_state == BOSS_FIGHT:
            if boss:
                hits = pygame.sprite.spritecollide(player, boss_group, False)
                if hits:
                    if player.shield_active:
                        player.shield_active = False
                        player.image.fill(GREEN) # Revert player color
                        boss.health -= 20 # Boss takes damage if player is shielded and hits it
                        print(f"Boss health (shield hit): {boss.health}")
                        if boss.health <= 0:
                            boss.kill()
                            boss = None
                            game_state = GAME_OVER
                            print("BOSS DEFEATED! Game Over (for now).")
                            running = False
                    else:
                        running = False # Game Over

        # --- Draw / render ---
        screen.fill(BLACK)

        # Draw stars
        for star in stars:
            star.update()
            star.draw(screen)

        all_sprites.draw(screen)
        if boss:
            boss.draw_health_bar(screen)

        # *after* drawing everything, flip the display
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()