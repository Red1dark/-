"""
Сапёр Новое Поколение by Red1dark

Установка и запуск:
1. Установить Python 3.12+ и Pygame: pip install pygame
2. Сохранить этот файл как sapper.py
3. Запустить: python sapper.py

Управление:
- ЛКМ — открыть клетку
- ПКМ — поставить/убрать флаг
- F11 — переключить полноэкранный/оконный режим
- Кнопка «Новая игра» — перезапуск
- Главный экран: выбрать уровень сложности

Особенности:
- Полноэкранный режим с корректным переключением
- Анимации открытия клеток и взрывов (частицы)
- Центрированные кнопки в меню
- Пульсирующий градиентный фон
- Свечение текста
"""

import pygame
import random
import sys
import math

# --- Инициализация Pygame ---
pygame.init()

# --- Цвета ---
COLOR_BG_TOP = (25, 25, 30)
COLOR_BG_BOTTOM = (50, 50, 60)
COLOR_OPEN_CELL = (60, 60, 70)
COLOR_TEXT = (220, 220, 220)
COLOR_HIGHLIGHT = (100, 200, 255, 128)
COLOR_PARTICLE = (255, 255, 100)

COLOR_NUMBERS = {
    1: (50, 150, 255),
    2: (0, 200, 100),
    3: (220, 50, 50),
    4: (200, 200, 255),
    5: (180, 180, 180),
    6: (255, 200, 0),
    7: (255, 100, 200),
    8: (255, 255, 255),
}

# --- Шрифты ---
FONT_NUM = pygame.font.SysFont("arial", 24, bold=True)
FONT_UI = pygame.font.SysFont("arial", 16, bold=True)
FONT_STATUS = pygame.font.SysFont("arial", 28, bold=True)
FONT_MENU = pygame.font.SysFont("arial", 20, bold=True)
FONT_TITLE = pygame.font.SysFont("arial", 36, bold=True)

# --- Уровни сложности ---
LEVELS = {
    "Лёгкий": {"size": 5, "mines": 5},
    "Средний": {"size": 10, "mines": 10},
    "Нормальный": {"size": 15, "mines": 30},
    "Сложный": {"size": 20, "mines": 80},
    "Хардкор": {"size": 25, "mines": 150}
}

# --- Настройки ---
CELL_SIZE = 40
DEFAULT_SCREEN_WIDTH = 800
DEFAULT_SCREEN_HEIGHT = 600
SCREEN_WIDTH = DEFAULT_SCREEN_WIDTH
SCREEN_HEIGHT = DEFAULT_SCREEN_HEIGHT
FPS = 60
fullscreen = False

# --- Экран ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Сапёр Новое Поколение by Red1dark")
clock = pygame.time.Clock()

# --- Игровые переменные ---
GRID_SIZE = 10
MINES_COUNT = 10
current_level = None
mines_field = []
opened = []
flags = []
game_over = False
you_win = False
mines_left = MINES_COUNT
in_menu = True

# --- Частицы для анимаций ---
particles = []

class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.life = 30
        self.max_life = 30

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Гравитация
        self.life -= 1

    def draw(self, surface):
        alpha = int(255 * (self.life / self.max_life))
        color = (*COLOR_PARTICLE[:3], alpha)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 3)

def add_particles(x, y, count=10):
    for _ in range(count):
        particles.append(Particle(x, y))

def update_particles():
    global particles
    particles = [p for p in particles if p.life > 0]
    for p in particles:
        p.update()

def draw_particles(surface):
    for p in particles:
        p.draw(surface)

# --- Кнопки меню ---
menu_buttons = []
def create_menu_buttons():
    global menu_buttons
    button_width = 400
    button_height = 50
    start_y = (SCREEN_HEIGHT - 250) // 2
    menu_buttons = [
        {"text": "Лёгкий (5x5, 5 мин)", "rect": pygame.Rect((SCREEN_WIDTH - button_width)//2, start_y, button_width, button_height), "level": "Лёгкий"},
        {"text": "Средний (10x10, 10 мин)", "rect": pygame.Rect((SCREEN_WIDTH - button_width)//2, start_y + 60, button_width, button_height), "level": "Средний"},
        {"text": "Нормальный (15x15, 30 мин)", "rect": pygame.Rect((SCREEN_WIDTH - button_width)//2, start_y + 120, button_width, button_height), "level": "Нормальный"},
        {"text": "Сложный (20x20, 80 мин)", "rect": pygame.Rect((SCREEN_WIDTH - button_width)//2, start_y + 180, button_width, button_height), "level": "Сложный"},
        {"text": "Хардкор (25x25, 150 мин)", "rect": pygame.Rect((SCREEN_WIDTH - button_width)//2, start_y + 240, button_width, button_height), "level": "Хардкор"}
    ]

# --- Функции игры ---
def new_game(level_name):
    global mines_field, opened, flags, game_over, you_win, mines_left, GRID_SIZE, MINES_COUNT, in_menu, current_level, particles, SCREEN_WIDTH, SCREEN_HEIGHT, screen
    current_level = level_name
    in_menu = False
    GRID_SIZE = LEVELS[level_name]["size"]
    MINES_COUNT = LEVELS[level_name]["mines"]
    mines_left = MINES_COUNT
    particles = []

    # Определяем размер окна
    SCREEN_WIDTH = max(DEFAULT_SCREEN_WIDTH, GRID_SIZE * CELL_SIZE + 40)
    SCREEN_HEIGHT = max(DEFAULT_SCREEN_HEIGHT, GRID_SIZE * CELL_SIZE + 140)
    if not fullscreen:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    else:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption(f"Сапёр {level_name} | By Red1dark")
    create_menu_buttons()

    mines_field = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
    opened = [[False] * GRID_SIZE for _ in range(GRID_SIZE)]
    flags = [[False] * GRID_SIZE for _ in range(GRID_SIZE)]
    game_over = False
    you_win = False

    # Ставим мины
    count = 0
    while count < MINES_COUNT:
        x = random.randint(0, GRID_SIZE - 1)
        y = random.randint(0, GRID_SIZE - 1)
        if mines_field[y][x] == -1:
            continue
        mines_field[y][x] = -1
        count += 1

    # Числа
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if mines_field[y][x] == -1:
                continue
            mines_field[y][x] = count_mines_around(x, y)

def count_mines_around(x, y):
    cnt = 0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and mines_field[ny][nx] == -1:
                cnt += 1
    return cnt

def open_cell(x, y):
    global game_over
    if x < 0 or x >= GRID_SIZE or y < 0 or y >= GRID_SIZE:
        return
    if opened[y][x] or flags[y][x]:
        return
    opened[y][x] = True
    add_particles(x * CELL_SIZE + CELL_SIZE//2, y * CELL_SIZE + CELL_SIZE//2, 5)

    if mines_field[y][x] == -1:
        game_over = True
        add_particles(x * CELL_SIZE + CELL_SIZE//2, y * CELL_SIZE + CELL_SIZE//2, 20)
        return

    if mines_field[y][x] == 0:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE and not opened[ny][nx]:
                    open_cell(nx, ny)

def toggle_flag(x, y):
    global mines_left
    if x < 0 or x >= GRID_SIZE or y < 0 or y >= GRID_SIZE:
        return
    if not opened[y][x] and not (game_over or you_win):
        flags[y][x] = not flags[y][x]
        mines_left += -1 if flags[y][x] else 1
        add_particles(x * CELL_SIZE + CELL_SIZE//2, y * CELL_SIZE + CELL_SIZE//2, 3)

def check_win():
    global you_win
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if mines_field[y][x] != -1 and not opened[y][x]:
                return
    if not game_over:
        you_win = True
        add_particles(SCREEN_WIDTH//2, SCREEN_HEIGHT//2, 50)

def toggle_fullscreen():
    global fullscreen, screen, SCREEN_WIDTH, SCREEN_HEIGHT
    fullscreen = not fullscreen
    if fullscreen:
        info = pygame.display.Info()
        SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    else:
        SCREEN_WIDTH = max(DEFAULT_SCREEN_WIDTH, GRID_SIZE * CELL_SIZE + 40)
        SCREEN_HEIGHT = max(DEFAULT_SCREEN_HEIGHT, GRID_SIZE * CELL_SIZE + 140)
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    create_menu_buttons()

def draw_background():
    for y in range(SCREEN_HEIGHT):
        ratio = y / SCREEN_HEIGHT
        r = int(COLOR_BG_TOP[0] * (1 - ratio) + COLOR_BG_BOTTOM[0] * ratio)
        g = int(COLOR_BG_TOP[1] * (1 - ratio) + COLOR_BG_BOTTOM[1] * ratio)
        b = int(COLOR_BG_TOP[2] * (1 - ratio) + COLOR_BG_BOTTOM[2] * ratio)
        pulse = int(10 * math.sin(pygame.time.get_ticks() / 1000))
        r, g, b = max(0, min(255, r + pulse)), max(0, min(255, g + pulse)), max(0, min(255, b + pulse))
        pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

def draw_closed_cell(rect):
    pygame.draw.rect(screen, (40, 40, 50), rect, border_radius=8)
    pygame.draw.rect(screen, (20, 20, 30), rect, 2, border_radius=8)

def draw_open_cell(rect):
    pygame.draw.rect(screen, COLOR_OPEN_CELL, rect, border_radius=8)
    pygame.draw.rect(screen, (90, 90, 100), rect, 1, border_radius=8)

def draw_mine(rect, exploded=False):
    cx, cy = rect.center
    radius = CELL_SIZE // 2 - 6
    color = (255, 50, 50) if exploded else (0, 0, 0)
    pygame.draw.circle(screen, color, (cx, cy), radius)
    for angle in range(0, 360, 45):
        dx = int((radius + 4) * math.cos(math.radians(angle)))
        dy = int((radius + 4) * math.sin(math.radians(angle)))
        pygame.draw.line(screen, (0, 0, 0), (cx, cy), (cx + dx, cy + dy), 2)
    pygame.draw.circle(screen, (200, 200, 200), (cx - 5, cy - 5), 4)

def draw_flag(rect):
    cx, cy = rect.center
    pole_h = CELL_SIZE - 10
    pole_rect = pygame.Rect(cx - 2, cy - pole_h // 2, 3, pole_h)
    pygame.draw.rect(screen, (180, 180, 180), pole_rect)
    flag_points = [
        (cx, cy - pole_h // 2 + 5),
        (cx, cy - pole_h // 2 + 20),
        (cx + 15, cy - pole_h // 2 + 12),
    ]
    pygame.draw.polygon(screen, (220, 50, 50), flag_points)

def draw_field():
    field_start_x = (SCREEN_WIDTH - GRID_SIZE * CELL_SIZE) // 2
    field_start_y = (SCREEN_HEIGHT - GRID_SIZE * CELL_SIZE - 100) // 2
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            rect = pygame.Rect(field_start_x + x * CELL_SIZE, field_start_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if opened[y][x]:
                draw_open_cell(rect)
                if mines_field[y][x] > 0:
                    num = mines_field[y][x]
                    txt = FONT_NUM.render(str(num), True, COLOR_NUMBERS[num])
                    screen.blit(txt, txt.get_rect(center=rect.center))
                elif mines_field[y][x] == -1:
                    draw_mine(rect, exploded=game_over)
            else:
                draw_closed_cell(rect)
                if flags[y][x]:
                    draw_flag(rect)
    if game_over:
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                if mines_field[y][x] == -1 and not opened[y][x]:
                    rect = pygame.Rect(field_start_x + x * CELL_SIZE, field_start_y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    draw_mine(rect)

def draw_menu():
    draw_background()
    title = FONT_TITLE.render("Сапёр Новое Поколение", True, COLOR_TEXT)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))
    mouse_pos = pygame.mouse.get_pos()
    for button in menu_buttons:
        hovered = button["rect"].collidepoint(mouse_pos)
        pygame.draw.rect(screen, (80, 80, 90) if hovered else (70, 70, 80), button["rect"], border_radius=10)
        pygame.draw.rect(screen, (150, 150, 160), button["rect"], 2, border_radius=10)
        txt = FONT_MENU.render(button["text"], True, COLOR_TEXT)
        screen.blit(txt, txt.get_rect(center=button["rect"].center))
    sign = FONT_UI.render("By Red1dark", True, (180, 180, 180))
    screen.blit(sign, (SCREEN_WIDTH // 2 - sign.get_width() // 2, SCREEN_HEIGHT - 40))
    draw_particles(screen)

def draw_ui():
    field_start_x = (SCREEN_WIDTH - GRID_SIZE * CELL_SIZE) // 2
    field_start_y = (SCREEN_HEIGHT - GRID_SIZE * CELL_SIZE - 100) // 2
    ui_y = field_start_y + GRID_SIZE * CELL_SIZE + 20
    mines_txt = FONT_UI.render(f"Осталось мин: {mines_left}", True, COLOR_TEXT)
    screen.blit(mines_txt, (SCREEN_WIDTH // 2 - mines_txt.get_width() // 2, ui_y))
    button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 80, ui_y + 30, 160, 40)
    mouse_pos = pygame.mouse.get_pos()
    hovered = button_rect.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (80, 80, 90) if hovered else (70, 70, 80), button_rect, border_radius=6)
    pygame.draw.rect(screen, (150, 150, 160), button_rect, 2, border_radius=6)
    txt = FONT_UI.render("Новая игра", True, COLOR_TEXT)
    screen.blit(txt, txt.get_rect(center=button_rect.center))
    if game_over:
        msg = FONT_STATUS.render("Игра окончена!", True, (255, 60, 60))
        screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, ui_y + 80))
    elif you_win:
        msg = FONT_STATUS.render("Победа!", True, (60, 255, 60))
        screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, ui_y + 80))
    sign = FONT_UI.render("By Red1dark", True, (180, 180, 180))
    screen.blit(sign, (SCREEN_WIDTH // 2 - sign.get_width() // 2, SCREEN_HEIGHT - 20))
    draw_particles(screen)

# --- Инициализация ---
create_menu_buttons()

# --- Основной цикл ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                toggle_fullscreen()
        elif event.type == pygame.VIDEORESIZE:
            if not fullscreen:
                SCREEN_WIDTH, SCREEN_HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
                create_menu_buttons()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if in_menu:
                for button in menu_buttons:
                    if button["rect"].collidepoint(event.pos):
                        new_game(button["level"])
            else:
                field_start_x = (SCREEN_WIDTH - GRID_SIZE * CELL_SIZE) // 2
                field_start_y = (SCREEN_HEIGHT - GRID_SIZE * CELL_SIZE - 100) // 2
                button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 80, field_start_y + GRID_SIZE * CELL_SIZE + 50, 160, 40)
                if button_rect.collidepoint(event.pos):
                    new_game(current_level)
                elif not (game_over or you_win) and event.pos[1] >= field_start_y and event.pos[1] < field_start_y + GRID_SIZE * CELL_SIZE:
                    rel_x = event.pos[0] - field_start_x
                    rel_y = event.pos[1] - field_start_y
                    x, y = rel_x // CELL_SIZE, rel_y // CELL_SIZE
                    if 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE:
                        open_cell(x, y)
                        check_win()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and not in_menu:
            if not (game_over or you_win):
                field_start_x = (SCREEN_WIDTH - GRID_SIZE * CELL_SIZE) // 2
                field_start_y = (SCREEN_HEIGHT - GRID_SIZE * CELL_SIZE - 100) // 2
                if event.pos[1] >= field_start_y and event.pos[1] < field_start_y + GRID_SIZE * CELL_SIZE:
                    rel_x = event.pos[0] - field_start_x
                    rel_y = event.pos[1] - field_start_y
                    x, y = rel_x // CELL_SIZE, rel_y // CELL_SIZE
                    if 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE:
                        toggle_flag(x, y)

    update_particles()
    draw_background()
    if in_menu:
        draw_menu()
    else:
        draw_field()
        draw_ui()
    pygame.display.flip()
    clock.tick(FPS)