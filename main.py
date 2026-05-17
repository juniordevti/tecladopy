import pygame
import random
import math
import time
from pynput import keyboard

pygame.init()

# =========================
# CONFIGURAÇÕES
# =========================

WIDTH, HEIGHT = 1400, 850

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RhythmScope Keyboard Visualizer")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
key_font = pygame.font.SysFont("Arial", 20, bold=True)
input_font = pygame.font.SysFont("Consolas", 34, bold=True)

particles = []
keypress_times = []

energy = 0

pressed_keys = set()

typed_text = ""

# =========================
# INPUT VISUAL
# =========================

input_rect = pygame.Rect(
    180,
    320,
    1040,
    90
)

# =========================
# TECLADO VISUAL
# =========================

keyboard_layout = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
    ["Z", "X", "C", "V", "B", "N", "M"]
]

key_rects = {}

KEY_WIDTH = 70
KEY_HEIGHT = 70
KEY_MARGIN = 10

start_y = 500

# =========================
# PARTÍCULAS
# =========================

class Particle:

    def __init__(self, x, y, speed, color, size):

        self.x = x
        self.y = y
        self.speed = speed
        self.color = color
        self.size = size

        self.angle = random.uniform(0, math.pi * 2)

        self.life = 255

    def update(self):

        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

        self.life -= 4

        self.size *= 0.985

    def draw(self):

        if self.life <= 0:
            return

        surface = pygame.Surface(
            (int(self.size * 2), int(self.size * 2)),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            surface,
            (*self.color, max(0, int(self.life))),
            (int(self.size), int(self.size)),
            max(1, int(self.size))
        )

        screen.blit(
            surface,
            (self.x - self.size, self.y - self.size)
        )

# =========================
# CRIAR PARTÍCULAS
# =========================

def create_particles(amount, intensity):

    for _ in range(amount):

        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)

        color = (
            min(255, intensity * 8),
            random.randint(120, 255),
            255
        )

        particles.append(
            Particle(
                x,
                y,
                random.uniform(1, 6 + intensity / 10),
                color,
                random.randint(3, 10)
            )
        )

# =========================
# EVENTOS DO TECLADO
# =========================

def on_press(key):

    global energy
    global typed_text

    try:

        k = key.char.upper()

        pressed_keys.add(k)

        typed_text += key.char

        now = time.time()

        keypress_times.append(now)

        while keypress_times and now - keypress_times[0] > 2:
            keypress_times.pop(0)

        energy = len(keypress_times)

        create_particles(
            random.randint(8, 20),
            energy
        )

    except:

        if key == keyboard.Key.backspace:
            typed_text = typed_text[:-1]

        elif key == keyboard.Key.space:
            typed_text += " "

        elif key == keyboard.Key.enter:
            typed_text += "\n"

def on_release(key):

    try:

        k = key.char.upper()

        if k in pressed_keys:
            pressed_keys.remove(k)

    except:
        pass

listener = keyboard.Listener(
    on_press=on_press,
    on_release=on_release
)

listener.start()

# =========================
# DESENHAR TECLADO
# =========================

def draw_keyboard():

    row_y = start_y

    for row in keyboard_layout:

        row_width = len(row) * (KEY_WIDTH + KEY_MARGIN)

        start_x = (WIDTH - row_width) // 2

        for col_index, key in enumerate(row):

            x = start_x + col_index * (KEY_WIDTH + KEY_MARGIN)
            y = row_y

            rect = pygame.Rect(
                x,
                y,
                KEY_WIDTH,
                KEY_HEIGHT
            )

            key_rects[key] = rect

            if key in pressed_keys:

                color = (0, 200, 255)

                glow = pygame.Surface(
                    (KEY_WIDTH + 20, KEY_HEIGHT + 20),
                    pygame.SRCALPHA
                )

                pygame.draw.rect(
                    glow,
                    (0, 200, 255, 80),
                    glow.get_rect(),
                    border_radius=18
                )

                screen.blit(glow, (x - 10, y - 10))

            else:
                color = (40, 40, 60)

            pygame.draw.rect(
                screen,
                color,
                rect,
                border_radius=12
            )

            pygame.draw.rect(
                screen,
                (120, 120, 160),
                rect,
                2,
                border_radius=12
            )

            text = key_font.render(
                key,
                True,
                (255, 255, 255)
            )

            text_rect = text.get_rect(center=rect.center)

            screen.blit(text, text_rect)

        row_y += KEY_HEIGHT + KEY_MARGIN

# =========================
# SISTEMA DE VELOCIDADE
# =========================

def get_speed_level(energy):

    if energy <= 5:
        return "LENTO", (100, 255, 100)

    elif energy <= 15:
        return "NORMAL", (255, 255, 100)

    elif energy <= 30:
        return "RÁPIDO", (255, 170, 0)

    elif energy <= 50:
        return "INSANO", (255, 80, 80)

    else:
        return "GODLIKE", (255, 0, 255)

# =========================
# LOOP PRINCIPAL
# =========================

running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # Fundo
    background_intensity = min(100, energy * 2)

    screen.fill((5, 5, 20 + background_intensity))

    # Partículas
    for particle in particles[:]:

        particle.update()

        particle.draw()

        if particle.life <= 0 or particle.size <= 0.5:
            particles.remove(particle)

    # Ondas centrais
    center_x = WIDTH // 2
    center_y = 220

    wave_radius = 60 + energy * 5

    pygame.draw.circle(
        screen,
        (50, 150, 255),
        (center_x, center_y),
        wave_radius,
        3
    )

    pygame.draw.circle(
        screen,
        (180, 50, 255),
        (center_x, center_y),
        wave_radius + 30,
        2
    )

    # =========================
    # INPUT CYBERPUNK
    # =========================

    glow_surface = pygame.Surface(
        (input_rect.width + 40, input_rect.height + 40),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        glow_surface,
        (0, 180, 255, 50),
        glow_surface.get_rect()
    )

    screen.blit(
        glow_surface,
        (input_rect.x - 20, input_rect.y - 20)
    )

    pygame.draw.rect(
        screen,
        (0, 0, 0),
        input_rect
    )

    pygame.draw.rect(
        screen,
        (0, 200, 255),
        input_rect,
        3
    )

    visible_text = typed_text[-45:]

    text_surface = input_font.render(
        visible_text,
        True,
        (0, 220, 255)
    )

    screen.blit(
        text_surface,
        (input_rect.x + 20, input_rect.y + 25)
    )

    # Cursor piscando
    if int(time.time() * 2) % 2 == 0:

        cursor_x = input_rect.x + 25 + text_surface.get_width()

        pygame.draw.rect(
            screen,
            (0, 220, 255),
            (
                cursor_x,
                input_rect.y + 20,
                4,
                45
            )
        )

    # Título
    # Assinatura
    signature_font = pygame.font.SysFont(
        "Consolas",
        22,
        bold=True
    )

    signature = signature_font.render(
        "ŇỮĆŁΞΔŘΔ¡̳Ň - Junior TI",
        True,
        (0, 220, 255)
    )

    screen.blit(signature, (40, 30))

    

    # Energia
    energy_text = font.render(
        f"Energia: {energy}",
        True,
        (180, 220, 255)
    )

    screen.blit(energy_text, (40, 70))

    # instrução
    instruction = font.render(
        "Digite no teclado físico 👨‍💻",
        True,
        (120, 180, 255)
    )

    screen.blit(instruction, (40, 110))

    # teclado
    draw_keyboard()

    # =========================
    # PLACAR DE VELOCIDADE
    # =========================

    speed_level, speed_color = get_speed_level(energy)

    score_rect = pygame.Rect(
        WIDTH - 320,
        30,
        260,
        160
    )

    pygame.draw.rect(
        screen,
        (10, 10, 20),
        score_rect
    )

    pygame.draw.rect(
        screen,
        speed_color,
        score_rect,
        3
    )

    glow_surface = pygame.Surface(
        (score_rect.width + 30, score_rect.height + 30),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        glow_surface,
        (*speed_color, 50),
        glow_surface.get_rect()
    )

    screen.blit(
        glow_surface,
        (score_rect.x - 15, score_rect.y - 15)
    )

    score_title = font.render(
        "Typing Speed",
        True,
        (255, 255, 255)
    )

    screen.blit(
        score_title,
        (score_rect.x + 20, score_rect.y + 15)
    )

    level_font = pygame.font.SysFont(
        "Arial",
        34,
        bold=True
    )

    level_text = level_font.render(
        speed_level,
        True,
        speed_color
    )

    screen.blit(
        level_text,
        (score_rect.x + 20, score_rect.y + 55)
    )

    count_text = font.render(
        f"Teclas/s: {energy}",
        True,
        (180, 220, 255)
    )

    screen.blit(
        count_text,
        (score_rect.x + 20, score_rect.y + 115)
    )

    pygame.display.flip()

pygame.quit()