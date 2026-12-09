import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 1200, 800

screen = pygame.display.set_mode((WIDTH, HEIGHT))
logo_original = pygame.image.load("logo.png").convert_alpha()
logo_original = pygame.transform.smoothscale(logo_original, (90, 90))

logo_mask = pygame.Surface((90, 90), pygame.SRCALPHA)
pygame.draw.circle(logo_mask, (255, 255, 255, 255), (45, 45), 45)

logo_original.blit(
    logo_mask,
    (0, 0),
    special_flags=pygame.BLEND_RGBA_MULT
)

logo = logo_original
pygame.display.set_caption("ART ENGINE | ASCII HEART")

clock = pygame.time.Clock()

BLACK = (3, 3, 7)

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@#$%&*+<=>"

COLORS = [
    (120, 0, 0),
    (170, 0, 0),
    (200, 0, 0),
    (230, 0, 0),
    (255, 0, 0),
    (255, 20, 20)
]

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2

SCALE_X = 15
SCALE_Y = 15

FORMATION_DURATION = 9.0
TOTAL_CHARS = 1800

font_cache = {}


def heart_inside(x, y):
    return (
        (x*x + y*y - 1)**3
        - x*x*y**3
    ) <= 0


def generate_targets():

    targets = []

    spacing = 10

    start_x = -1.3
    end_x = 1.3

    start_y = -1.3
    end_y = 1.3

    y = start_y

    while y <= end_y:

        x = start_x

        while x <= end_x:

            if heart_inside(x, y):

                adjusted_x = x
                adjusted_y = y

                if adjusted_y > 0.65 and abs(adjusted_x) < 0.35:
                    adjusted_y -= 0.22 * (
                        1 - abs(adjusted_x) / 0.35
                    )

                if adjusted_y > 0.15 and abs(adjusted_x) > 0.15:
                    adjusted_x *= 1.08

                px = CENTER_X + adjusted_x * SCALE_X * 17
                py = CENTER_Y - adjusted_y * SCALE_Y * 19

                targets.append((px, py))

            x += 0.035

        y += 0.035

    random.shuffle(targets)

    return targets


def get_font(size):

    if size not in font_cache:

        font_cache[size] = pygame.font.SysFont(
            "Consolas",
            size,
            bold=True
        )

    return font_cache[size]


class Character:

    def __init__(self, target, delay):

        self.target_x, self.target_y = target

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)

        self.start_x = self.x
        self.start_y = self.y

        self.char = random.choice(CHARS)
        self.color = random.choice(COLORS)

        self.size = random.randint(13, 15)

        self.delay = delay
        self.progress = 0

        self.alpha = 0

        self.offset = random.uniform(0, math.pi * 2)
        self.wave_speed = random.uniform(0.5, 1.5)

        self.font = get_font(self.size)

    def update(self, elapsed, pulse):

        if elapsed < self.delay:
            return

        duration = FORMATION_DURATION

        progress = min(
            1,
            (elapsed - self.delay) / duration
        )

        self.progress = 1 - (1 - progress) ** 3

        self.x = (
            self.start_x
            + (self.target_x - self.start_x) * self.progress
        )

        self.y = (
            self.start_y
            + (self.target_y - self.start_y) * self.progress
        )

        self.alpha = min(255, int(progress * 255))

        if random.random() < 0.025:
            self.char = random.choice(CHARS)

        if progress >= 1:

            wave = math.sin(
                elapsed * self.wave_speed + self.offset
            )

            self.x = self.target_x + wave * 1.2 * pulse
            self.y = self.target_y + math.cos(
                elapsed * self.wave_speed + self.offset
            ) * 1.2 * pulse

    def draw(self, surface):

        if self.alpha <= 0:
            return

        text = self.font.render(
            self.char,
            True,
            self.color
        )

        text.set_alpha(self.alpha)

        surface.blit(
            text,
            (int(self.x), int(self.y))
        )


def create_heart():

    targets = generate_targets()

    characters = []

    for target in targets:

        delay = random.uniform(0, 5.0)

        characters.append(
            Character(target, delay)
        )

    random.shuffle(characters)

    return characters


background_particles = []

for _ in range(100):

    background_particles.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "speed": random.uniform(10, 35),
        "size": random.randint(1, 2)
    })


def draw_background(elapsed):

    for p in background_particles:

        p["y"] += p["speed"] / 60

        if p["y"] > HEIGHT:
            p["y"] = 0
            p["x"] = random.randint(0, WIDTH)

        pygame.draw.circle(
            screen,
            (45, 10, 20),
            (int(p["x"]), int(p["y"])),
            p["size"]
        )


characters = create_heart()

start_time = pygame.time.get_ticks()

running = True
paused = False
pause_start = 0
total_paused = 0

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_SPACE:

                if not paused:
                    paused = True
                    pause_start = pygame.time.get_ticks()

                else:
                    paused = False
                    total_paused += (
                        pygame.time.get_ticks() - pause_start
                    )

            if event.key == pygame.K_r:

                characters = create_heart()
                start_time = pygame.time.get_ticks()
                total_paused = 0
                paused = False

            if event.key == pygame.K_s:

                pygame.image.save(
                    screen,
                    "ascii_heart.png"
                )

                print("Image saved!")

    if not paused:

        elapsed = (
            pygame.time.get_ticks()
            - start_time
            - total_paused
        ) / 1000

        screen.fill(BLACK)

        draw_background(elapsed)

        logo_x = WIDTH - logo.get_width() - 30
        logo_y = 25

        screen.blit(logo, (logo_x, logo_y))

        pulse = 1.0

        if elapsed > 12:
            pulse = 1 + 0.025 * math.sin(elapsed * 3)

        for character in characters:
            character.update(elapsed, pulse)
            character.draw(screen)

        pygame.display.flip()

pygame.quit()