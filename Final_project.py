import pygame
import random
import time
import sys

# === 1. GLOBAL INITIALIZATION & SETUP ===
pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

# Load background assets
bg_surface = pygame.image.load("images.jpg").convert()
bg_surface = pygame.transform.scale(bg_surface, (800, 600))

# Shared text logging dictionary
game_state = {
    "log_message": "Use ARROW KEYS to move! Press E to shoot! Press W for base attack!"
}


# === 2. DECLARE BLUEPRINT TEMPLATE CLASSES ===
class football:
    def __init__(self, name, goals, trophies, ballondor):
        self.name = name
        self.goals = goals
        self.trophies = trophies
        self.ballondor = ballondor

    def take_trophies(self, damage):
        damage_taken = max(0, damage - self.ballondor)
        self.goals -= int(damage_taken)
        return damage_taken

    def take_ballondor(self, target):
        damage = self.ballondor * 2
        damage_dealt = target.take_trophies(damage)
        return damage_dealt

    def is_alive(self):
        return self.goals > 0


class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, direction_x):
        super().__init__()
        self.image = pygame.image.load("socc3r.jpg").convert_alpha()
        self.image = pygame.transform.scale(self.image, (20, 20))

        if direction_x == -1:
            self.image = pygame.transform.flip(self.image, True, False)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = 12
        self.direction_x = direction_x

    def update(self):
        self.rect.x += self.speed * self.direction_x
        if self.rect.right < 0 or self.rect.left > 800:
            self.kill()


class EnemyProjectile(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load("socc3r.jpg").convert_alpha()
        self.image = pygame.transform.scale(self.image, (20, 20))
        self.image = pygame.transform.flip(self.image, True, False)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = 10

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()


class europe(football):
    def __init__(self, name, goals, trophies, ballondor, ucl):
        super().__init__(name, goals, trophies, ballondor)
        self.ucl = ucl

        self.idle_frames = [
            pygame.transform.scale(pygame.image.load("New_Piskel.png").convert_alpha(), (120, 120)),
            pygame.transform.scale(pygame.image.load("New_Piskel(1).png").convert_alpha(), (120, 120))
        ]
        self.walk_frames = [
            pygame.transform.scale(pygame.image.load("New_Piskel(2).png").convert_alpha(), (120, 120)),
            pygame.transform.scale(pygame.image.load("New_Piskel(3).png").convert_alpha(), (120, 120))
        ]

        self.frame_index = 0
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect(topleft=(50, 350))
        self.facing_direction = 1

    def european_elite(self, target):
        respect = 50
        your_respect = random.randint(0, 100)
        if your_respect >= respect:
            damage = self.ballondor * 2.5 * self.ucl
        else:
            damage = max(10, (self.ballondor * .5) - self.ucl)

        damage_dealt = target.take_trophies(damage)
        return damage_dealt

    def animate(self, is_moving):
        current_list = self.walk_frames if is_moving else self.idle_frames
        self.frame_index += 0.1
        if self.frame_index >= len(current_list):
            self.frame_index = 0
        self.image = current_list[int(self.frame_index)]

    def move(self, speed_x, speed_y):
        self.rect.x += speed_x
        self.rect.y += speed_y

        if speed_x > 0:
            self.facing_direction = 1
        elif speed_x < 0:
            self.facing_direction = -1

        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(800, self.rect.right)
        self.rect.top = max(0, self.rect.top)
        self.rect.bottom = min(600, self.rect.bottom)

    def shoot(self, projectile_group):
        bullet = Projectile(self.rect.centerx, self.rect.centery, self.facing_direction)
        projectile_group.add(bullet)


class SouthA(football):
    def __init__(self, name, goals, trophies, ballondor, copaamerica):
        super().__init__(name, goals, trophies, ballondor)
        self.copaamerica = copaamerica

        self.idle_frames = [
            pygame.transform.scale(pygame.image.load("New_Piskel(4).png").convert_alpha(), (120, 120)),
            pygame.transform.scale(pygame.image.load("New_Piskel(5).png").convert_alpha(), (120, 120))
        ]
        self.walk_frames = [
            pygame.transform.scale(pygame.image.load("New_Piskel(6).png").convert_alpha(), (120, 120)),
            pygame.transform.scale(pygame.image.load("New_Piskel(7).png").convert_alpha(), (120, 120))
        ]

        self.frame_index = 0
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect(topleft=(550, 350))

    def animate(self, is_moving):
        current_list = self.walk_frames if is_moving else self.idle_frames
        self.frame_index += 0.1
        if self.frame_index >= len(current_list):
            self.frame_index = 0
        self.image = current_list[int(self.frame_index)]

    def worldcup(self, target, projectile_group):
        damage = self.ballondor * self.copaamerica * 2
        damage_dealt = target.take_trophies(damage)

        bullet = EnemyProjectile(self.rect.centerx, self.rect.centery)
        projectile_group.add(bullet)

        return damage_dealt


# === 3. CHARACTER CONFIGURATION STAGE ===
user_name = input("Enter your player name: ")
user_goals = random.randint(100, 975)
user_trophies = random.randint(1, 46)
user_ballondor = random.randint(2, 8)
ucl = random.randint(1, 6)

names = ["Messi", "Pele", "Maradona", "Neymar"]
enemy_name = random.choice(names)
enemy_goals = random.randint(100, 975)
enemy_trophies = random.randint(1, 46)
enemy_ballondor = random.randint(2, 8)
copaamerica = random.randint(1, 6)

user = europe(user_name, user_goals, user_trophies, user_ballondor, ucl)
enemy = SouthA(enemy_name, enemy_goals, enemy_trophies, enemy_ballondor, copaamerica)

projectiles = pygame.sprite.Group()
enemy_projectiles = pygame.sprite.Group()


# === 4. EXTRACTED GAME COMPONENT FUNCTION ===
def run_game_loop():
    """Contains only the active core loop execution engine code."""
    enemy_can_counter = True

    def trigger_enemy_counter():
        if enemy.is_alive():
            choice = random.choice([1, 2])
            if choice == 1:
                damage = enemy.worldcup(user, enemy_projectiles)
                game_state["log_message"] += f" | {enemy.name} fires a World Cup ball dealing {damage} damage!"
            elif choice == 2:
                damage = enemy.take_ballondor(user)
                game_state["log_message"] += f" | {enemy.name} counters with Base Attack ({damage} damage!)"

    running = True
    while running:
        keys = pygame.key.get_pressed()
        user_speed_x = 0
        user_speed_y = 0
        is_user_moving = False

        if keys[pygame.K_LEFT]:
            user_speed_x = -5
            is_user_moving = True
        if keys[pygame.K_RIGHT]:
            user_speed_x = 5
            is_user_moving = True
        if keys[pygame.K_UP]:
            user_speed_y = -5
            is_user_moving = True
        if keys[pygame.K_DOWN]:
            user_speed_y = 5
            is_user_moving = True

        if user.is_alive():
            user.move(user_speed_x, user_speed_y)

        projectiles.update()
        enemy_projectiles.update()

        if len(projectiles) == 0 and not enemy_can_counter:
            enemy_can_counter = True

        # User Ball Collision Checking
        hits = [p for p in projectiles if p.rect.colliderect(enemy.rect)]
        for ball in hits:
            ball.kill()
            if enemy.is_alive():
                damage = user.european_elite(enemy)
                game_state["log_message"] = f"{user.name}'s shot HITS {enemy.name} for {damage} damage!"

        # Enemy Ball Collision Checking
        player_hits = [p for p in enemy_projectiles if p.rect.colliderect(user.rect)]
        for ball in player_hits:
            ball.kill()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if user.is_alive() and enemy.is_alive():
                    if event.key == pygame.K_e:
                        if len(projectiles) == 0:
                            user.shoot(projectiles)
                            game_state["log_message"] = f"{user.name} fired a football shot!"

                            if enemy_can_counter:
                                trigger_enemy_counter()
                                enemy_can_counter = False

                    elif event.key == pygame.K_w:
                        damage = user.take_ballondor(enemy)
                        game_state["log_message"] = f"{user.name} uses close range attack dealing {damage} damage!"
                        trigger_enemy_counter()

        # Rendering Engine Component
        screen.blit(bg_surface, (0, 0))

        user_text = font.render(f"{user.name} (User) | Goals: {user.goals} | UCL: {user.ucl}", True, (255, 255, 255))
        enemy_text = font.render(f"{enemy.name} (CPU) | Goals: {enemy.goals} | Copa: {enemy.copaamerica}", True,
                                 (255, 255, 255))
        combat_log = font.render(game_state["log_message"], True, (255, 215, 0))

        screen.blit(user_text, (50, 100))
        screen.blit(enemy_text, (50, 150))
        screen.blit(combat_log, (50, 250))

        user.animate(is_user_moving)
        enemy.animate(False)

        screen.blit(user.image, user.rect)
        screen.blit(enemy.image, enemy.rect)
        projectiles.draw(screen)
        enemy_projectiles.draw(screen)

        if not enemy.is_alive():
            screen.blit(font.render(f"{user.name} Wins the GOAT Debate!", True, (0, 255, 0)), (50, 350))
        elif not user.is_alive():
            screen.blit(font.render(f"{enemy.name} Wins the GOAT Debate!", True, (255, 0, 0)), (50, 350))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
