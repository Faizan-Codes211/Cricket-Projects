
import pygame
import math
import random

pygame.init()

# ---------------- WINDOW SETTINGS ----------------

WIDTH = 1100
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Snooker Game")

clock = pygame.time.Clock()

# ---------------- COLORS ----------------

WHITE = (255, 255, 255)
BLACK = (15, 15, 15)
GREEN = (25, 115, 65)
DARK_GREEN = (10, 75, 40)
BROWN = (105, 55, 25)
GOLD = (230, 190, 65)
RED = (210, 25, 35)

# ---------------- FONTS ----------------

font = pygame.font.SysFont("Arial", 24, bold=True)
small_font = pygame.font.SysFont("Arial", 17)
big_font = pygame.font.SysFont("Arial", 32, bold=True)

# ---------------- TABLE SETTINGS ----------------

TABLE_LEFT = 75
TABLE_RIGHT = 1025
TABLE_TOP = 85
TABLE_BOTTOM = 585

BALL_RADIUS = 12
POCKET_RADIUS = 24

POCKETS = [
    (TABLE_LEFT, TABLE_TOP),
    (WIDTH // 2, TABLE_TOP),
    (TABLE_RIGHT, TABLE_TOP),
    (TABLE_LEFT, TABLE_BOTTOM),
    (WIDTH // 2, TABLE_BOTTOM),
    (TABLE_RIGHT, TABLE_BOTTOM)
]

# ---------------- BALL CLASS ----------------

class Ball:

    def __init__(self, x, y, color, points, is_cue=False):

        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(0, 0)

        self.color = color
        self.points = points
        self.is_cue = is_cue
        self.active = True

    def draw(self):

        if not self.active:
            return

        pygame.draw.circle(
            screen,
            self.color,
            (int(self.pos.x), int(self.pos.y)),
            BALL_RADIUS
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (int(self.pos.x), int(self.pos.y)),
            BALL_RADIUS,
            1
        )

    def update(self):

        if not self.active:
            return

        self.pos += self.vel

        # Friction
        self.vel *= 0.985

        if self.vel.length() < 0.08:
            self.vel = pygame.Vector2(0, 0)

# ---------------- CREATE BALLS ----------------

balls = []

def create_balls():

    global balls

    balls = []

    # Cue ball
    cue_ball = Ball(
        300, 335,
        WHITE,
        0,
        True
    )

    balls.append(cue_ball)

    # Red balls in triangle formation
    start_x = 730
    start_y = 335

    for row in range(5):

        for col in range(row + 1):

            x = start_x + row * 22
            y = start_y + (col - row / 2) * 24

            balls.append(
                Ball(x, y, RED, 1)
            )

    # Colored balls
    colored_balls = [
        (450, 335, (255, 220, 0), 2),
        (500, 335, (0, 120, 0), 3),
        (550, 335, (130, 50, 180), 4),
        (600, 335, (100, 55, 25), 4),
        (650, 335, (30, 80, 200), 5),
        (680, 335, (220, 130, 0), 6),
        (700, 335, BLACK, 7)
    ]

    for x, y, color, points in colored_balls:

        balls.append(
            Ball(x, y, color, points)
        )


create_balls()

cue_ball = balls[0]

# ---------------- GAME VARIABLES ----------------

score = 0

charging = False
charge_start = 0
power = 0

MAX_POWER = 18

running = True

# ---------------- DRAW TABLE ----------------

def draw_table():

    screen.fill(BLACK)

    # Wooden table border
    pygame.draw.rect(
        screen,
        BROWN,
        (20, 25, 1060, 610),
        border_radius=30
    )

    # Green playing surface
    pygame.draw.rect(
        screen,
        GREEN,
        (
            TABLE_LEFT,
            TABLE_TOP,
            TABLE_RIGHT - TABLE_LEFT,
            TABLE_BOTTOM - TABLE_TOP
        )
    )

    # Table markings
    pygame.draw.line(
        screen,
        WHITE,
        (300, TABLE_TOP),
        (300, TABLE_BOTTOM),
        2
    )

    pygame.draw.arc(
        screen,
        WHITE,
        (180, 250, 240, 170),
        math.pi / 2,
        3 * math.pi / 2,
        2
    )

    # Pockets
    for x, y in POCKETS:

        pygame.draw.circle(
            screen,
            BLACK,
            (x, y),
            POCKET_RADIUS
        )

# ---------------- BALL COLLISIONS ----------------

def ball_collisions():

    for i in range(len(balls)):

        for j in range(i + 1, len(balls)):

            b1 = balls[i]
            b2 = balls[j]

            if not b1.active or not b2.active:
                continue

            difference = b2.pos - b1.pos
            distance = difference.length()

            minimum_distance = BALL_RADIUS * 2

            if distance < minimum_distance:

                if distance == 0:
                    difference = pygame.Vector2(1, 0)
                    distance = 1

                normal = difference / distance

                # Separate overlapping balls
                overlap = minimum_distance - distance

                b1.pos -= normal * (overlap / 2)
                b2.pos += normal * (overlap / 2)

                # Calculate collision response
                relative_velocity = b2.vel - b1.vel
                speed = relative_velocity.dot(normal)

                if speed < 0:

                    impulse = speed * normal

                    b1.vel += impulse
                    b2.vel -= impulse

# ---------------- WALL COLLISIONS ----------------

def wall_collisions():

    for ball in balls:

        if not ball.active:
            continue

        if ball.pos.x - BALL_RADIUS < TABLE_LEFT:
            ball.pos.x = TABLE_LEFT + BALL_RADIUS
            ball.vel.x *= -0.85

        if ball.pos.x + BALL_RADIUS > TABLE_RIGHT:
            ball.pos.x = TABLE_RIGHT - BALL_RADIUS
            ball.vel.x *= -0.85

        if ball.pos.y - BALL_RADIUS < TABLE_TOP:
            ball.pos.y = TABLE_TOP + BALL_RADIUS
            ball.vel.y *= -0.85

        if ball.pos.y + BALL_RADIUS > TABLE_BOTTOM:
            ball.pos.y = TABLE_BOTTOM - BALL_RADIUS
            ball.vel.y *= -0.85

# ---------------- POCKET DETECTION ----------------

def check_pockets():

    global score

    for ball in balls:

        if not ball.active:
            continue

        for pocket_x, pocket_y in POCKETS:

            distance = math.hypot(
                ball.pos.x - pocket_x,
                ball.pos.y - pocket_y
            )

            if distance < POCKET_RADIUS:

                ball.active = False
                ball.vel = pygame.Vector2(0, 0)

                if ball.is_cue:

                    # Replace cue ball after a scratch
                    ball.active = True
                    ball.pos = pygame.Vector2(300, 335)
                    ball.vel = pygame.Vector2(0, 0)

                else:

                    score += ball.points

                break

# ---------------- CHECK BALL MOVEMENT ----------------

def balls_moving():

    for ball in balls:

        if ball.active and ball.vel.length() > 0.1:
            return True

    return False

# ---------------- AIMING AND SHOOTING ----------------

def draw_aiming():

    if not cue_ball.active:
        return

    mouse_x, mouse_y = pygame.mouse.get_pos()

    direction = pygame.Vector2(
        mouse_x - cue_ball.pos.x,
        mouse_y - cue_ball.pos.y
    )

    if direction.length() == 0:
        return

    direction = direction.normalize()

    # Aim line
    pygame.draw.line(
        screen,
        WHITE,
        cue_ball.pos,
        cue_ball.pos + direction * 160,
        2
    )

    # Cue stick
    stick_start = cue_ball.pos - direction * 100
    stick_end = cue_ball.pos - direction * 22

    pygame.draw.line(
        screen,
        (190, 135, 75),
        stick_start,
        stick_end,
        7
    )

    # Power indicator
    if charging:

        pygame.draw.rect(
            screen,
            WHITE,
            (400, 650, 300, 15),
            2
        )

        pygame.draw.rect(
            screen,
            GOLD,
            (402, 652, int(power * 296 / MAX_POWER), 11)
        )

# ---------------- SCORE DISPLAY ----------------

def draw_ui():

    # Score
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    screen.blit(score_text, (30, 650))

    # Instructions
    instructions = small_font.render(
        "Hold LEFT CLICK to charge | Release to shoot | R: Restart | ESC: Exit",
        True,
        WHITE
    )

    screen.blit(instructions, (280, 680))

    # Power
    power_text = small_font.render(
        f"Power: {int(power / MAX_POWER * 100)}%",
        True,
        GOLD
    )

    screen.blit(power_text, (850, 650))

# ---------------- MAIN GAME LOOP ----------------

while running:

    clock.tick(60)

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Start charging
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if not balls_moving() and cue_ball.active:
                    charging = True
                    charge_start = pygame.time.get_ticks()

        # Shoot
        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1 and charging:

                if cue_ball.active and not balls_moving():

                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    direction = pygame.Vector2(
                        mouse_x - cue_ball.pos.x,
                        mouse_y - cue_ball.pos.y
                    )

                    if direction.length() > 0:

                        direction = direction.normalize()

                        power = min(
                            (pygame.time.get_ticks() - charge_start) / 60,
                            MAX_POWER
                        )

                        cue_ball.vel = direction * power

                charging = False
                power = 0

        # Restart game
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:

                create_balls()
                cue_ball = balls[0]
                score = 0
                charging = False
                power = 0

            if event.key == pygame.K_ESCAPE:
                running = False

    # Update power while charging
    if charging:

        power = min(
            (pygame.time.get_ticks() - charge_start) / 60,
            MAX_POWER
        )

    # Update physics
    for ball in balls:
        ball.update()

    ball_collisions()
    wall_collisions()
    check_pockets()

    # Draw everything
    draw_table()

    for ball in balls:
        ball.draw()

    if not balls_moving():
        draw_aiming()

    draw_ui()

    pygame.display.flip()

# ---------------- EXIT ----------------

pygame.quit()
