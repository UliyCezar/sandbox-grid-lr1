# render.py
# Всё, что рисуется на экране: тайлы, чанки, игрок, HUD и экраны меню.

import pygame
import os

from constants import (
    TILE_SIZE, WORLD_SIZE, CHUNK_SIZE, HUD_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    FONT_NAME, EMPTY, WOOD, STONE, EMPTY_DARK,
    COLOR_GRASS, COLOR_GRID, PLAYER,
    COLOR_HUD, COLOR_TEXT,
    COLOR_SELECT, COLOR_CHUNK, COLOR_PROGRESS_BG, COLOR_PROGRESS,
    COLOR_MENU_BG, COLOR_OVERLAY,
)
from constants import MINING_TIME

IMAGES = {}

def load_image(filename):
    # Собираем путь к файлу: папка, где лежит этот .py, затем assets, затем имя файла
    path = os.path.join(os.path.dirname(__file__), "assets", filename)
    image = pygame.image.load(path).convert() # читаем PNG с прозрачностью
    image.set_colorkey((255, 255, 255))
    return pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))   # подгоняем под 32x32

def load_images():
    IMAGES[EMPTY] = load_image("grass.png")
    IMAGES[WOOD] = load_image("wood.png")
    IMAGES[STONE] = load_image("brick.png")
    IMAGES[EMPTY_DARK] = load_image("grass_dark.png")
    IMAGES[PLAYER] = load_image("player.png")

def load_font(size, bold=False):
    return pygame.font.SysFont(FONT_NAME, size, bold=bold)


def get_camera(player):
    # Камера - это смещение мира в пикселях. Ставим игрока в центр окна,
    # но не даём камере выйти за края мира.
    view_height = SCREEN_HEIGHT - HUD_HEIGHT
    cam_x = player.col * TILE_SIZE + TILE_SIZE // 2 - SCREEN_WIDTH // 2
    cam_y = player.row * TILE_SIZE + TILE_SIZE // 2 - view_height // 2

    max_cam_x = WORLD_SIZE * TILE_SIZE - SCREEN_WIDTH
    max_cam_y = WORLD_SIZE * TILE_SIZE - view_height
    cam_x = max(0, min(cam_x, max_cam_x))
    cam_y = max(0, min(cam_y, max_cam_y))
    return cam_x, cam_y


def screen_to_cell(world, mouse_x, mouse_y, cam_x, cam_y):
    # Переводим координаты мыши на экране в номер клетки мира
    if mouse_y < HUD_HEIGHT:
        return None  # клик по панели HUD, это не клетка мира
    col = (mouse_x + cam_x) // TILE_SIZE
    row = (mouse_y - HUD_HEIGHT + cam_y) // TILE_SIZE
    if world.is_inside(col, row):
        return col, row
    return None


def draw_tile(screen, block, x, y):
    screen.blit(IMAGES[EMPTY], (x, y))
    if block == EMPTY:
        if (x // TILE_SIZE + y // TILE_SIZE) % 2 != 0:
            screen.blit(IMAGES[EMPTY_DARK], (x, y))
    elif block == WOOD:
        if (x // TILE_SIZE + y // TILE_SIZE) % 2 != 0:
            screen.blit(IMAGES[EMPTY_DARK], (x, y))
        screen.blit(IMAGES[WOOD], (x, y))
    elif block == STONE:
        if (x // TILE_SIZE + y // TILE_SIZE) % 2 != 0:
             screen.blit(IMAGES[EMPTY_DARK], (x, y))
        screen.blit(IMAGES[STONE], (x, y))
    pygame.draw.rect(screen, COLOR_GRID, (x, y, TILE_SIZE, TILE_SIZE), 1)

def draw_world(screen, world, cam_x, cam_y, show_chunks):
    view_height = SCREEN_HEIGHT - HUD_HEIGHT
    screen.set_clip(pygame.Rect(0, HUD_HEIGHT, SCREEN_WIDTH, view_height))

    # Мир разбит на чанки по CHUNK_SIZE x CHUNK_SIZE клеток.
    # Находим, какие чанки попадают в окно камеры, и рисуем только их.
    first_chunk_col = (cam_x // TILE_SIZE) // CHUNK_SIZE
    first_chunk_row = (cam_y // TILE_SIZE) // CHUNK_SIZE
    last_chunk_col = ((cam_x + SCREEN_WIDTH - 1) // TILE_SIZE) // CHUNK_SIZE
    last_chunk_row = ((cam_y + view_height - 1) // TILE_SIZE) // CHUNK_SIZE
    chunks_count = WORLD_SIZE // CHUNK_SIZE

    for chunk_row in range(first_chunk_row, last_chunk_row + 1):
        for chunk_col in range(first_chunk_col, last_chunk_col + 1):
            if not (0 <= chunk_col < chunks_count and 0 <= chunk_row < chunks_count):
                continue
            # Рисуем все клетки этого чанка
            for row in range(chunk_row * CHUNK_SIZE, (chunk_row + 1) * CHUNK_SIZE):
                for col in range(chunk_col * CHUNK_SIZE, (chunk_col + 1) * CHUNK_SIZE):
                    x = col * TILE_SIZE - cam_x
                    y = row * TILE_SIZE - cam_y + HUD_HEIGHT
                    draw_tile(screen, world.get_block(col, row), x, y)

            if show_chunks:
                # Рамка вокруг чанка
                cx = chunk_col * CHUNK_SIZE * TILE_SIZE - cam_x
                cy = chunk_row * CHUNK_SIZE * TILE_SIZE - cam_y + HUD_HEIGHT
                size = CHUNK_SIZE * TILE_SIZE
                pygame.draw.rect(screen, COLOR_CHUNK, (cx, cy, size, size), 2)

    screen.set_clip(None)


def cell_screen_pos(col, row, cam_x, cam_y):
    # Координаты левого верхнего угла клетки на экране
    return col * TILE_SIZE - cam_x, row * TILE_SIZE - cam_y + HUD_HEIGHT


def draw_player(screen, player, cam_x, cam_y):
    x, y = cell_screen_pos(player.col, player.row, cam_x, cam_y)
    screen.blit(IMAGES[PLAYER], (x, y))

def draw_mining_progress(screen, mining, cam_x, cam_y, now):
    # Полоска прогресса добычи над блоком, который ломаем
    if mining is None:
        return
    col, row, start_time, block = mining
    progress = (now - start_time) / MINING_TIME[block]
    progress = min(progress, 1.0)
    x, y = cell_screen_pos(col, row, cam_x, cam_y)
    pygame.draw.rect(screen, COLOR_SELECT, (x, y, TILE_SIZE, TILE_SIZE), 2)
    pygame.draw.rect(screen, COLOR_PROGRESS_BG, (x + 2, y - 6, TILE_SIZE - 4, 5))
    pygame.draw.rect(screen, COLOR_PROGRESS, (x + 2, y - 6, int((TILE_SIZE - 4) * progress), 5))


def draw_hover(screen, player, mouse_cell, cam_x, cam_y):
    # Подсвечиваем клетку под мышкой: зелёным, если с ней можно взаимодействовать,
    # красным, если она слишком далеко
    if mouse_cell is None:
        return
    col, row = mouse_cell
    x, y = cell_screen_pos(col, row, cam_x, cam_y)
    color = (80, 255, 80) if player.is_near(col, row) else (255, 80, 80)
    pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE), 2)


def draw_hud(screen, font, small_font, player, message):
    pygame.draw.rect(screen, COLOR_HUD, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))

    inv = player.inventory
    text = font.render("Инвентарь:   дерево: {}    камень: {}".format(
        inv["wood"], inv["stone"]), True, COLOR_TEXT)
    screen.blit(text, (12, 8))

    # Если есть подсказка-сообщение, показываем её вместо подсказки по управлению
    if not message:
        hint = small_font.render("WASD - ходить, ЛКМ - ломать, ПКМ - ставить",
                                 True, (180, 180, 180))
        screen.blit(hint, (SCREEN_WIDTH - hint.get_width() - 12, 42))
    else:
        msg = small_font.render(message, True, (255, 170, 120))
        screen.blit(msg, (SCREEN_WIDTH - msg.get_width() - 12, 40))

    # Показываем два слота выбора блока
    slots = [(WOOD, "1: дерево"), (STONE, "2: камень")]
    for i, (block, label) in enumerate(slots):
        x = 12 + i * 120
        y = 38
        rect = pygame.Rect(x, y, 110, 26)
        border = COLOR_SELECT if block == player.selected_block else (90, 90, 90)
        pygame.draw.rect(screen, border, rect, 2, border_radius=4)
        screen.blit(small_font.render(label, True, COLOR_TEXT), (x + 8, y + 4))


def draw_centered_lines(screen, lines, start_y):
    # Рисуем список строк по центру экрана. Каждая строка: (шрифт, текст, цвет)
    y = start_y
    for font, text, color in lines:
        surf = font.render(text, True, color)
        screen.blit(surf, ((SCREEN_WIDTH - surf.get_width()) // 2, y))
        y += surf.get_height() + 16


def draw_start_screen(screen, big_font, font):
    screen.fill(COLOR_MENU_BG)
    lines = [
        (big_font, "Симулятор выживания: Разрушаемый мир", COLOR_TEXT),
        (font, "Вариант 24. Лабораторная работа 1", (180, 200, 180)),
        (font, "", COLOR_TEXT),
        (font, "WASD - ходить по миру", COLOR_TEXT),
        (font, "Зажмите ЛКМ на соседнем блоке, чтобы добыть его", COLOR_TEXT),
        (font, "ПКМ - поставить выбранный блок рядом с собой", COLOR_TEXT),
        (font, "1 / 2 - выбрать дерево или камень для постройки", COLOR_TEXT),
        (font, "C - показать границы чанков", COLOR_TEXT),
        (font, "Esc - экран выхода с итогами", COLOR_TEXT),
        (font, "", COLOR_TEXT),
        (font, "Нажмите Enter или Пробел, чтобы начать", COLOR_SELECT),
    ]
    draw_centered_lines(screen, lines, 100)


def draw_exit_screen(screen, big_font, font, player, play_seconds):
    # Экран завершения: затемняем игру и показываем итоги
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_OVERLAY)
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(140, 90, SCREEN_WIDTH - 280, SCREEN_HEIGHT - 180)
    pygame.draw.rect(screen, COLOR_HUD, panel, border_radius=12)
    pygame.draw.rect(screen, COLOR_SELECT, panel, 2, border_radius=12)

    minutes = play_seconds // 60
    seconds = play_seconds % 60
    m, p, inv = player.mined, player.placed, player.inventory
    lines = [
        (big_font, "Выход из игры", COLOR_SELECT),
        (font, "Время в игре: {} мин {} сек".format(minutes, seconds), COLOR_TEXT),
        (font, "", COLOR_TEXT),
        (font, "Добыто блоков: {}".format(player.total_mined()), COLOR_TEXT),
        (font, "   дерево: {}    камень: {}".format(m["wood"], m["stone"]), (200, 200, 200)),
        (font, "Построено блоков: {}".format(player.total_placed()), COLOR_TEXT),
        (font, "   дерево: {}    камень: {}".format(p["wood"], p["stone"]), (200, 200, 200)),
        (font, "Осталось в инвентаре: дерево {}, камень {}".format(
            inv["wood"], inv["stone"]), COLOR_TEXT),
        (font, "", COLOR_TEXT),
        (font, "Enter - продолжить игру", (140, 230, 140)),
        (font, "Esc или Q - выйти", (255, 150, 150)),
    ]
    draw_centered_lines(screen, lines, 115)


def draw_game(screen, font, small_font, world, player, mining, show_chunks, message, now):
    # Один кадр игры
    cam_x, cam_y = get_camera(player)
    screen.fill(COLOR_GRASS)
    draw_world(screen, world, cam_x, cam_y, show_chunks)
    mouse_cell = screen_to_cell(world, *pygame.mouse.get_pos(), cam_x, cam_y)
    draw_hover(screen, player, mouse_cell, cam_x, cam_y)
    draw_player(screen, player, cam_x, cam_y)
    draw_mining_progress(screen, mining, cam_x, cam_y, now)
    draw_hud(screen, font, small_font, player, message)
