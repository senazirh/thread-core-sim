import pygame
import sys
import time
import random

pygame.init()

WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Hyper-Threading Simülasyonu")

font = pygame.font.SysFont("Arial", 20)

WHITE = (245, 245, 245)
LIGHT_BLUE = (173, 216, 230)
LIGHT_GREEN = (144, 238, 144)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
PRIORITY_COLOR = (255, 200, 100)
SPECIAL_COLOR = (255, 100, 100)
BAR_COLORS = [(0, 200, 0), (200, 200, 0), (200, 100, 0), (200, 0, 0)]
BUTTON_SHADOW = (180, 180, 180)
BUTTON_BG = (220, 240, 255)
TIME_BG = (200, 230, 255)
TIME_SHADOW = (150, 150, 255)

clock = pygame.time.Clock()
hyper_threading_enabled = True
mouse_pos = (0, 0)

class Button:
    def __init__(self, x, y, w, h, text, action):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action = action

    def draw(self, surface):
        hovered = self.rect.collidepoint(mouse_pos)
        bg_color = LIGHT_BLUE if hovered else BUTTON_BG
        shadow = self.rect.move(3, 3)
        pygame.draw.rect(surface, BUTTON_SHADOW, shadow, border_radius=8)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, DARK_GRAY, self.rect, 2, border_radius=8)
        text_surf = font.render(self.text, True, BLACK)
        surface.blit(text_surf, (self.rect.centerx - text_surf.get_width()//2, self.rect.centery - text_surf.get_height()//2))

    def check_click(self, pos):
        if self.rect.collidepoint(pos):
            self.action()

class Core:
    def __init__(self, x, y, name):
        self.x, self.y = x, y
        self.name = name
        self.threads = []
        self.bar_starts = []

    def initialize_slots(self, ht):
        count = 2 if ht else 1
        self.threads = [None] * count
        self.bar_starts = [None] * count

    def draw(self, surface):
        label = font.render(self.name, True, BLACK)
        surface.blit(label, (self.x - label.get_width() // 2, self.y - 100))
        for i in range(len(self.threads)):
            offset = -30 + 60 * i
            cx, cy = self.x + offset, self.y
            pygame.draw.circle(surface, GRAY, (cx+4, cy+4), 22)
            pygame.draw.circle(surface, LIGHT_GREEN if self.threads[i] is None else GRAY, (cx, cy), 20)
            pygame.draw.circle(surface, WHITE, (cx-7, cy-7), 5)
            num = font.render(str(i), True, BLACK)
            surface.blit(num, (cx - num.get_width()//2, cy - num.get_height()//2))
            if self.threads[i] is not None and self.bar_starts[i] is not None:
                t = self.threads[i]
                elapsed = time.time() - t.execution_start_time
                dur = t.duration
                if elapsed < dur:
                    ratio = elapsed / dur
                    ratio *= 1.15
                    if ratio > 1:
                        ratio = 1
                    bw = int(60 * ratio)
                    col = BAR_COLORS[int(ratio * (len(BAR_COLORS)-1))]
                    bar_y_offset = 30 + (i * 14)
                    pygame.draw.rect(surface, col, (cx - 30, cy + bar_y_offset, bw, 10), border_radius=5)
                    pygame.draw.rect(surface, DARK_GRAY, (cx - 30, cy + bar_y_offset, 60, 10), 2, border_radius=5)

class ThreadObj:
    def __init__(self, name):
        self.name = name
        self.x, self.y = -50, random.randint(HEIGHT//2, HEIGHT-50)
        self.target_x, self.target_y = self.x, self.y
        self.target_core = None
        self.slot = None
        self.moving = False
        self.duration = random.uniform(3, 8)
        self.priority = random.random() < 0.3
        self.execution_start_time = None
        self.allowed_cores = None

    def draw(self, surface):
        pygame.draw.circle(surface, GRAY, (int(self.x+3), int(self.y+3)), 18)
        if self.allowed_cores:
            color = SPECIAL_COLOR
        elif self.priority:
            color = PRIORITY_COLOR
        else:
            color = LIGHT_BLUE
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 16)
        pygame.draw.circle(surface, WHITE, (int(self.x-7), int(self.y-7)), 5)
        text = font.render(self.name, True, BLACK)
        surface.blit(text, (self.x - text.get_width()//2, self.y - 35))
        if self.allowed_cores:
            short_names = [core.replace("Core ", "C") for core in self.allowed_cores]
            atext = font.render(f"{', '.join(short_names)}", True, DARK_GRAY)
            surface.blit(atext, (self.x - atext.get_width()//2, self.y + 20))

    def move(self):
        dx = (self.target_x - self.x) / 12
        dy = (self.target_y - self.y) / 12
        self.x += dx
        self.y += dy
        return abs(self.x - self.target_x) < 3 and abs(self.y - self.target_y) < 3

cores, threads, completed = [], [], []
counter, start = 0, None

def update_waiting_positions():
    waiting = sorted([t for t in threads if t.target_core is None], key=lambda t: not t.priority)
    for idx, t in enumerate(waiting):
        t.target_x = 100
        t.target_y = HEIGHT // 2 + 120 + idx * 40
        t.moving = True

def reset():
    global threads, counter, start, completed
    threads, counter, start, completed = [], 0, None, []
    for c in cores:
        c.initialize_slots(hyper_threading_enabled)

def select(n):
    reset()
    cores.clear()
    for i in range(n):
        c = Core((i+1)*WIDTH//(n+1), 250, f"C{i}")
        c.initialize_slots(hyper_threading_enabled)
        cores.append(c)

def send():
    global counter, start
    if start is None:
        start = time.time()
    t = ThreadObj(f"T{counter}")
    if counter % 5 == 0:
        t.allowed_cores = ["C0", "C1"]
    threads.append(t)
    counter += 1
    update_waiting_positions()

def toggle():
    global hyper_threading_enabled
    hyper_threading_enabled = not hyper_threading_enabled
    reset()

def close_game():
    pygame.quit()
    sys.exit()

# Çarpı şeklindeki Kapat butonunu sağ üst köşeye ekliyoruz
buttons = [Button(x, y, w, h, t, a) for x, y, w, h, t, a in [
    (40, 20, 100, 40, "2 Core", lambda: select(2)),
    (160, 20, 100, 40, "4 Core", lambda: select(4)),
    (280, 20, 100, 40, "8 Core", lambda: select(8)),
    (400, 20, 120, 40, "Gönder", send),
    (540, 20, 160, 40, "HT Aç/Kapat", toggle),
    (WIDTH - 50, 20, 40, 40, "×", close_game)  # Çarpı simgesi ile Kapat butonu
]]

select(4)

while True:
    mouse_pos = pygame.mouse.get_pos()
    screen.fill(WHITE)

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif e.type == pygame.MOUSEBUTTONDOWN:
            for b in buttons:
                b.check_click(e.pos)

    for t in [t for t in threads if t.target_core is None]:
        if t.move():
            t.moving = False

    free = [(c, i) for c in cores for i in range(len(c.threads)) if c.threads[i] is None]
    random.shuffle(free)

    for t in sorted([t for t in threads if t.target_core is None and not t.moving], key=lambda t: not t.priority):
        if t.allowed_cores:
            available = [f for f in free if f[0].name in t.allowed_cores]
        else:
            available = free

        if available:
            c, i = available.pop()
            if (c, i) in free:
                free.remove((c, i))
            c.threads[i] = t
            c.bar_starts[i] = time.time()
            t.execution_start_time = time.time()
            t.target_core, t.slot = c, i
            t.target_x = c.x + (-30 + 60 * i)
            t.target_y = c.y - 40
            t.moving = True

    for t in list(threads):
        if t.target_core and t.moving:
            if t.move():
                t.moving = False
        elif t.target_core and not t.moving:
            if t.execution_start_time and time.time() - t.execution_start_time >= t.duration:
                completed.append((t.name, round(t.duration, 2)))
                t.target_core.threads[t.slot] = None
                threads.remove(t)

    for b in buttons:
        b.draw(screen)
    for c in cores:
        c.draw(screen)
    for t in threads:
        t.draw(screen)

    if start is not None:
        et = int(time.time() - start)
        text = font.render(f"Süre: {et}s", True, BLACK)
        box = pygame.Rect(WIDTH - 200, 20, text.get_width() + 20, text.get_height() + 10)
        pygame.draw.rect(screen, TIME_SHADOW, box.move(2, 2), border_radius=8)
        pygame.draw.rect(screen, TIME_BG, box, border_radius=8)
        pygame.draw.rect(screen, DARK_GRAY, box, 2, border_radius=8)
        screen.blit(text, (box.x + 10, box.y + 5))

    ht_txt = font.render(f"HT: {'Açık' if hyper_threading_enabled else 'Kapalı'}", True, BLACK)
    box2 = pygame.Rect(WIDTH - 200, 60, ht_txt.get_width() + 20, ht_txt.get_height() + 10)
    pygame.draw.rect(screen, TIME_SHADOW, box2.move(2, 2), border_radius=8)
    pygame.draw.rect(screen, TIME_BG, box2, border_radius=8)
    pygame.draw.rect(screen, DARK_GRAY, box2, 2, border_radius=8)
    screen.blit(ht_txt, (box2.x + 10, box2.y + 5))

    for i, (n, tm) in enumerate(completed[-8:]):
        screen.blit(font.render(f"{n}: {tm}s", True, BLACK), (WIDTH - 200, HEIGHT - 20 - 20 * i))

    pygame.display.flip()
    clock.tick(60)