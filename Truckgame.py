
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# ---------------- WINDOW SETTINGS ----------------

WIDTH = 900
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Truck Racing Game")

clock = pygame.time.Clock()

# ---------------- COLORS ----------------

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (25, 130, 45)
DARK_GREEN = (15, 95, 30)
ROAD = (55, 55, 55)
YELLOW = (255, 220, 0)
RED = (220, 30, 30)
BLUE = (30, 100, 230)
ORANGE = (240, 120, 20)
GREY = (150, 150, 150)

# ---------------- FONTS ----------------

font = pygame.font.SysFont("Arial", 28, bold=True)
small_font = pygame.font.SysFont("Arial", 20)
big_font = pygame.font.SysFont("Arial", 55, bold=True)

# ---------------- ROAD SETTINGS ----------------

ROAD_LEFT = 200
ROAD_RIGHT = 700
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

LANES = [
    280,
    405,
    530,
    655
]

# ---------------- GAME VARIABLES ----------------

player_x = 405
player_y = 540

player_width = 65
player_height = 115

player_speed = 6
game_speed = 5

score = 0
high_score = 0

road_line_y = 0

enemies = []

spawn_timer = 0

game_over = False
running = True
game_started = False

# ---------------- DRAW PLAYER TRUCK ----------------

def draw_player_truck(x, y):

    # Wheels
    pygame.draw.rect(screen, BLACK, (x - 7, y + 18, 10, 28))
    pygame.draw.rect(screen, BLACK, (x + 62, y + 18, 10, 28))

    pygame.draw.rect(screen, BLACK, (x - 7, y + 75, 10, 28))
    pygame.draw.rect(screen, BLACK, (x + 62, y + 75, 10, 28))

    # Truck body
    pygame.draw.rect(
        screen,
        BLUE,
        (x, y, player_width, player_height),
        border_radius=8
    )

    # Front cabin
    pygame.draw.rect(
        screen,
        (30, 60, 160),
        (x + 7, y + 5, 51, 35),
        border_radius=6
    )

    # Windshield
    pygame.draw.rect(
        screen,
        (130, 210, 240),
        (x + 12, y + 10, 41, 20),
        border_radius=4
    )

    # Cabin divider
    pygame.draw.line(
        screen,
        WHITE,
        (x + 32, y + 10),
        (x + 32, y + 30),
        2
    )

    # Cargo section
    pygame.draw.rect(
        screen,
        ORANGE,
        (x + 6, y + 47, 53, 58),
        border_radius=5
    )

    pygame.draw.line(
        screen,
        WHITE,
        (x + 10, y + 65),
        (x + 55, y + 65),
        2
    )

    # Headlights
    pygame.draw.rect(screen, YELLOW, (x + 5, y, 12, 6))
    pygame.draw.rect(screen, YELLOW, (x + 48, y, 12, 6))

# ---------------- DRAW ENEMY VEHICLES ----------------

def draw_enemy(enemy):

    x = enemy["x"]
    y = enemy["y"]
    color = enemy["color"]
    vehicle_type = enemy["type"]

    # Wheels
    pygame.draw.rect(screen, BLACK, (x - 5, y + 18, 8, 25))
    pygame.draw.rect(screen, BLACK, (x + 62, y + 18, 8, 25))
    pygame.draw.rect(screen, BLACK, (x - 5, y + 72, 8, 25))
    pygame.draw.rect(screen, BLACK, (x + 62, y + 72, 8, 25))

    # Vehicle body
    pygame.draw.rect(
        screen,
        color,
        (x, y, 65, 105),
        border_radius=8
    )

    # Windshield
    pygame.draw.rect(
        screen,
        (130, 210, 240),
        (x + 9, y + 12, 47, 25),
        border_radius=5
    )

    # Rear window
    pygame.draw.rect(
        screen,
        (130, 210, 240),
        (x + 9, y + 68, 47, 22),
        border_radius=5
    )

    if vehicle_type == "truck":

        pygame.draw.rect(
            screen,
            color,
            (x + 5, y + 38, 55, 30)
        )

    # Tail lights
    pygame.draw.rect(screen, RED, (x + 5, y + 95, 12, 6))
    pygame.draw.rect(screen, RED, (x + 48, y + 95, 12, 6))

# ---------------- DRAW ROAD ----------------

def draw_road():

    global road_line_y

    screen.fill(GREEN)

    # Grass decoration
    for y in range(0, HEIGHT, 80):

        pygame.draw.circle(
            screen,
            DARK_GREEN,
            (80, (y + road_line_y) % HEIGHT),
            5
        )

        pygame.draw.circle(
            screen,
            DARK_GREEN,
            (820, (y + road_line_y) % HEIGHT),
            5
        )

    # Main road
    pygame.draw.rect(
        screen,
        ROAD,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Road edges
    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_LEFT, 0),
        (ROAD_LEFT, HEIGHT),
        5
    )

    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_RIGHT, 0),
        (ROAD_RIGHT, HEIGHT),
        5
    )

    # Moving lane markings
    for lane_x in [325, 450, 575]:

        for y in range(-100, HEIGHT, 100):

            line_y = (y + road_line_y) % (HEIGHT + 100) - 50

            pygame.draw.rect(
                screen,
                YELLOW,
                (lane_x - 3, line_y, 6, 50)
            )

    road_line_y += game_speed

# ---------------- CREATE ENEMY VEHICLE ----------------

def create_enemy():

    lane = random.choice(LANES)

    colors = [
        RED,
        ORANGE,
        (180, 50, 180),
        (40, 180, 180),
        GREY
    ]

    vehicle_type = random.choice(["car", "truck"])

    enemies.append({
        "x": lane,
        "y": -130,
        "color": random.choice(colors),
        "type": vehicle_type,
        "speed": random.uniform(1.0, 2.5)
    })

# ---------------- MOVE ENEMIES ----------------

def move_enemies():

    global score

    for enemy in enemies[:]:

        enemy["y"] += game_speed + enemy["speed"]

        if enemy["y"] > HEIGHT:

            enemies.remove(enemy)
            score += 10

# ---------------- COLLISION DETECTION ----------------

def check_collision():

    player_rect = pygame.Rect(
        player_x + 5,
        player_y + 5,
        player_width - 10,
        player_height - 10
    )

    for enemy in enemies:

        enemy_rect = pygame.Rect(
            enemy["x"] + 5,
            enemy["y"] + 5,
            55,
            95
        )

        if player_rect.colliderect(enemy_rect):
            return True

    return False

# ---------------- DISPLAY SCORE ----------------

def draw_score():

    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    speed_text = font.render(
        f"Speed: {game_speed}",
        True,
        YELLOW
    )

    screen.blit(score_text, (20, 20))
    screen.blit(speed_text, (20, 60))

    high_text = small_font.render(
        f"Best: {high_score}",
        True,
        WHITE
    )

    screen.blit(high_text, (20, 100))

# ---------------- START SCREEN ----------------

def start_screen():

    screen.fill(DARK_GREEN)

    title = big_font.render(
        "TRUCK RACING",
        True,
        YELLOW
    )

    subtitle = font.render(
        "Highway Challenge",
        True,
        WHITE
    )

    instruction = small_font.render(
        "Press SPACE to Start",
        True,
        WHITE
    )

    controls = small_font.render(
        "Move: LEFT / RIGHT or A / D",
        True,
        WHITE
    )

    speed_controls = small_font.render(
        "Speed: UP / DOWN",
        True,
        WHITE
    )

    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 190))
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 270))
    screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, 370))
    screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, 430))
    screen.blit(speed_controls, (WIDTH // 2 - speed_controls.get_width() // 2, 470))

    pygame.display.update()

# ---------------- GAME OVER SCREEN ----------------

def game_over_screen():

    screen.fill(BLACK)

    title = big_font.render(
        "GAME OVER!",
        True,
        RED
    )

    final_score = font.render(
        f"Your Score: {score}",
        True,
        WHITE
    )

    best_score = font.render(
        f"Best Score: {high_score}",
        True,
        YELLOW
    )

    restart = small_font.render(
        "Press R to Restart",
        True,
        WHITE
    )

    exit_text = small_font.render(
        "Press ESC to Exit",
        True,
        WHITE
    )

    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
    screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, 310))
    screen.blit(best_score, (WIDTH // 2 - best_score.get_width() // 2, 365))
    screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 440))
    screen.blit(exit_text, (WIDTH // 2 - exit_text.get_width() // 2, 480))

    pygame.display.update()

# ---------------- RESET GAME ----------------

def reset_game():

    global player_x, game_speed, score
    global enemies, spawn_timer, game_over
    global road_line_y

    player_x = 405
    game_speed = 5
    score = 0
    enemies = []
    spawn_timer = 0
    road_line_y = 0
    game_over = False

# ---------------- MAIN GAME LOOP ----------------

while running:

    clock.tick(60)

    # ---------------- EVENTS ----------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if not game_started and event.key == pygame.K_SPACE:

                game_started = True

            elif game_over:

                if event.key == pygame.K_r:
                    reset_game()

                elif event.key == pygame.K_ESCAPE:
                    running = False

            elif game_started:

                if event.key == pygame.K_ESCAPE:
                    running = False

    # ---------------- START SCREEN ----------------

    if not game_started:

        start_screen()
        continue

    # ---------------- GAME OVER ----------------

    if game_over:

        game_over_screen()
        continue

    # ---------------- PLAYER CONTROLS ----------------

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player_x -= player_speed

    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player_x += player_speed

    if keys[pygame.K_UP]:
        game_speed = min(game_speed + 0.08, 14)

    if keys[pygame.K_DOWN]:
        game_speed = max(game_speed - 0.12, 3)

    # Keep player inside road
    player_x = max(
        ROAD_LEFT + 10,
        min(player_x, ROAD_RIGHT - player_width - 10)
    )

    # ---------------- SPAWN TRAFFIC ----------------

    spawn_timer += 1

    spawn_delay = max(30, 85 - int(score / 100))

    if spawn_timer >= spawn_delay:

        create_enemy()
        spawn_timer = 0

    # ---------------- UPDATE GAME ----------------

    draw_road()

    move_enemies()

    # Draw enemies
    for enemy in enemies:
        draw_enemy(enemy)

    # Draw player
    draw_player_truck(player_x, player_y)

    # Score display
    draw_score()

    # Collision
    if check_collision():

        game_over = True
        high_score = max(high_score, score)

    # Increase difficulty gradually
    if score > 0 and score % 100 == 0:
        game_speed = min(game_speed + 0.01, 14)

    pygame.display.update()

# ---------------- EXIT ----------------

pygame.quit()
sys.exit()
