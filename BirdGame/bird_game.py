import pygame
import sys

# ================== ALAP INIT ==================
pygame.init()
WIDTH, HEIGHT = 800, 450
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🐦 Bird Game")
clock = pygame.time.Clock()

GRAVITY = 0.8
FPS = 60

# ================== SZÍNEK ==================
SKY = (135, 206, 235)
GREEN = (50, 200, 50)
RED = (200, 50, 50)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 230, 0)
ORANGE = (255, 150, 0)
PURPLE = (180, 80, 255)

# ================== BETŰTÍPUS ==================
font = pygame.font.SysFont(None, 26)
big_font = pygame.font.SysFont(None, 40)

# ================== SPRITE BETÖLTÉS ==================
player_img = pygame.image.load("assets/player.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (48, 36))

enemy_img = pygame.image.load("assets/enemy.png").convert_alpha()
enemy_img = pygame.transform.scale(enemy_img, (40, 30))

npc_img = pygame.image.load("assets/npc.png").convert_alpha()
npc_img = pygame.transform.scale(npc_img, (40, 30))

boss_img = pygame.image.load("assets/boss.png").convert_alpha()
boss_img = pygame.transform.scale(boss_img, (120, 90))

# ================== PLAYER ==================
player = pygame.Rect(100, 300, 48, 36)
player_vel_y = 0
player_speed = 5
on_ground = False

player_hp = 5
player_invincible = 0

# közelharc
attacking = False
attack_timer = 0
ATTACK_TIME = 15

wing_offset = 0
wing_dir = 1

# ================== LÖVEDÉKEK ==================
projectiles = []
PROJECTILE_SPEED = 8

boss_projectiles = []
BOSS_PROJECTILE_SPEED = 4
boss_shoot_timer = 0

# ================== PLATFORMOK ==================
def get_platforms_for_level(level):
    if level == 1:
        return [
            pygame.Rect(0, 420, 800, 30),
            pygame.Rect(200, 350, 150, 20),
            pygame.Rect(450, 300, 150, 20),
            pygame.Rect(650, 250, 120, 20),
        ]
    elif level == 2:
        return [
            pygame.Rect(0, 420, 800, 30),
            pygame.Rect(150, 360, 120, 20),
            pygame.Rect(320, 300, 120, 20),
            pygame.Rect(520, 240, 120, 20),
            pygame.Rect(700, 180, 80, 20),
        ]
    else:  # LEVEL 3
        return [
            pygame.Rect(0, 420, 800, 30),
            pygame.Rect(200, 320, 150, 20),
            pygame.Rect(450, 260, 150, 20),
        ]

platforms = get_platforms_for_level(1)

# ================== SZINTEK ==================
current_level = 1

def create_enemies_for_level(level):
    enemies = []
    if level == 1:
        count = 2
    elif level == 2:
        count = 3
    else:
        count = 2

    for i in range(count):
        enemies.append({
            "rect": pygame.Rect(250 + i * 150, 390, 40, 30),
            "dir": 1,
            "speed": 1.5 + level * 0.3,
            "alive": True
        })
    return enemies

enemies = create_enemies_for_level(current_level)

# ================== BOSS ==================
boss = {
    "rect": pygame.Rect(550, 200, 120, 90),
    "hp": 5,
    "alive": False
}

# ================== NPC ==================
npc = pygame.Rect(720, 390, 40, 30)

# ================== SZINTVÁLTÁS FUNKCIÓ ==================
def next_level():
    global current_level, platforms, enemies, player, boss
    if current_level < 3:
        current_level += 1
        platforms = get_platforms_for_level(current_level)
        enemies = create_enemies_for_level(current_level)
        player.x = 50
        player.y = 300
        if current_level == 3:
            boss["alive"] = True
            boss["hp"] = 5

# ================== GAME LOOP ==================
running = True
while running:
    clock.tick(FPS)

    # -------- EVENTS --------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # BAL KLKK: lövés
                projectiles.append(pygame.Rect(player.centerx, player.centery, 10, 4))

            if event.button == 3 and player.colliderect(npc):
                # JOBB KLKK: szintváltás
                next_level()

    keys = pygame.key.get_pressed()

    # -------- PLAYER --------
    if keys[pygame.K_a]:
        player.x -= player_speed
    if keys[pygame.K_d]:
        player.x += player_speed

    if keys[pygame.K_SPACE] and on_ground:
        player_vel_y = -12
        on_ground = False

    player_vel_y += GRAVITY
    player.y += player_vel_y

    on_ground = False
    for p in platforms:
        if player.colliderect(p) and player_vel_y > 0:
            player.bottom = p.top
            player_vel_y = 0
            on_ground = True

    # -------- ENEMY --------
    for e in enemies:
        if not e["alive"]:
            continue
        e["rect"].x += e["dir"] * e["speed"]
        if e["rect"].left < 100 or e["rect"].right > 780:
            e["dir"] *= -1

        # PLAYER-ENEMY ütközés
        if player.colliderect(e["rect"]) and player_invincible == 0:
            player_hp -= 1
            player_invincible = 60
            player.x = 50  # visszadobás a szint elejére
            player.y = 300

    # -------- PROJECTILE-ENEMY ütközés --------
    for proj in projectiles[:]:
        proj.x += PROJECTILE_SPEED
        for e in enemies:
            if e["alive"] and proj.colliderect(e["rect"]):
                e["alive"] = False
                if proj in projectiles:
                    projectiles.remove(proj)
                break
        if proj.right > WIDTH:
            projectiles.remove(proj)

    # -------- BOSS --------
    if current_level == 3 and boss["alive"]:
        boss_shoot_timer += 1
        if boss_shoot_timer > 90:
            boss_shoot_timer = 0
            boss_projectiles.append(
                pygame.Rect(boss["rect"].left, boss["rect"].centery, 12, 6)
            )

    for bp in boss_projectiles[:]:
        bp.x -= BOSS_PROJECTILE_SPEED
        if bp.colliderect(player) and player_invincible == 0:
            player_hp -= 1
            player_invincible = 60
            boss_projectiles.remove(bp)
        elif bp.right < 0:
            boss_projectiles.remove(bp)

    for proj in projectiles[:]:
        if current_level == 3 and boss["alive"] and proj.colliderect(boss["rect"]):
            boss["hp"] -= 1
            projectiles.remove(proj)
            if boss["hp"] <= 0:
                boss["alive"] = False

    # -------- INVINCIBILITY TIMER --------
    if player_invincible > 0:
        player_invincible -= 1

    # -------- DRAW --------
    screen.fill(SKY)

    for p in platforms:
        pygame.draw.rect(screen, GREEN, p)

    for e in enemies:
        if e["alive"]:
            screen.blit(enemy_img, e["rect"])

    for proj in projectiles:
        pygame.draw.rect(screen, ORANGE, proj)

    if boss["alive"]:
        screen.blit(boss_img, boss["rect"])
        for bp in boss_projectiles:
            pygame.draw.rect(screen, PURPLE, bp)

    screen.blit(npc_img, npc)
    screen.blit(player_img, (player.x, player.y))

    screen.blit(font.render(f"HP: {player_hp}", True, BLACK), (10, 10))
    screen.blit(font.render(f"LEVEL: {current_level}", True, BLACK), (10, 35))

    pygame.display.flip()

    # -------- GAME OVER CHECK --------
    if player_hp <= 0:
        running = False

# ================== GAME OVER ==================
screen.fill(SKY)
screen.blit(big_font.render("GAME OVER", True, RED), (300, 200))
pygame.display.flip()
pygame.time.wait(3000)
pygame.quit()
sys.exit()