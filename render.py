# render.py
# Отрисовка: мир, игрок, HUD, стартовый экран и экран итогов.

import os

import pygame

from constants import (
    TILE_SIZE, WORLD_SIZE, CHUNK_SIZE, HUD_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    FONT_NAME, EMPTY, WOOD, STONE, EMPTY_DARK, PLAYER, MINING_TIME,
    COLOR_GRID, COLOR_HUD, COLOR_TEXT, COLOR_SELECT,
    COLOR_PROGRESS_BG, COLOR_PROGRESS, COLOR_MENU_BG, COLOR_OVERLAY,
)

IMAGES = {}


def load_image(filename):
    # Путь к картинке: папка этого файла, затем assets
    path = os.path.join(os.path.dirname(__file__), "assets", filename)
    image = pygame.image.load(path).convert()
    image.set_colorkey((255, 255, 255))   # белый фон картинки делаем прозрачным
    return pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))


def load_images():
    IMAGES[EMPTY] = load_image("grass.png")
    IMAGES[WOOD] = load_image("wood.png")
    IMAGES[STONE] = load_image("brick.png")
    IMAGES[EMPTY_DARK] = load_image("grass_dark.png")
    IMAGES[PLAYER] = load_image("player.png")


def load_font(size, bold=False):
    return pygame.font.SysFont(FONT_NAME, size, bold=bold)


def get_camera(player):
    # Смещение мира так, чтобы игрок был в центре окна, но камера не выходила за края
    view_height = SCREEN_HEIGHT - HUD_HEIGHT
    cam_x = player.col * TILE_SIZE - SCREEN_WIDTH // 2
    cam_y = player.row * TILE_SIZE - view_height // 2
    cam_x = max(0, min(cam_x, WORLD_SIZE * TILE_SIZE - SCREEN_WIDTH))
    cam_y = max(0, min(cam_y, WORLD_SIZE * TILE_SIZE - view_height))
    return cam_x, cam_y


def screen_to_cell(world, mouse_x, mouse_y, cam_x, cam_y):
    # Переводим координаты мыши в номер клетки. None, если это не клетка мира
    if mouse_y < HUD_HEIGHT:
        return None
    col = (mouse_x + cam_x) // TILE_SIZE
    row = (mouse_y - HUD_HEIGHT + cam_y) // TILE_SIZE
    if world.is_inside(col, row):
        return col, row
    return None


def cell_screen_pos(col, row, cam_x, cam_y):
    return col * TILE_SIZE - cam_x, row * TILE_SIZE - cam_y + HUD_HEIGHT


def draw_tile(screen, block, col, row, x, y):
    # Трава, на каждой второй клетке тёмная
    if (col + row) % 2 == 0:
        screen.blit(IMAGES[EMPTY], (x, y))
    else:
        screen.blit(IMAGES[EMPTY_DARK], (x, y))
    if block != EMPTY:
        screen.blit(IMAGES[block], (x, y))
    pygame.draw.rect(screen, COLOR_GRID, (x, y, TILE_SIZE, TILE_SIZE), 1)


def draw_world(screen, world, cam_x, cam_y):
    view_height = SCREEN_HEIGHT - HUD_HEIGHT
    # Номера первого и последнего видимого тайла
    first_col = cam_x // TILE_SIZE
    first_row = cam_y // TILE_SIZE
    last_col = (cam_x + SCREEN_WIDTH - 1) // TILE_SIZE
    last_row = (cam_y + view_height - 1) // TILE_SIZE

    # Мир разбит на чанки 10x10. Рисуем только чанки, в которых есть видимые тайлы
    for chunk_row in range(first_row // CHUNK_SIZE, last_row // CHUNK_SIZE + 1):
        for chunk_col in range(first_col // CHUNK_SIZE, last_col // CHUNK_SIZE + 1):
            for row in range(chunk_row * CHUNK_SIZE, (chunk_row + 1) * CHUNK_SIZE):
                for col in range(chunk_col * CHUNK_SIZE, (chunk_col + 1) * CHUNK_SIZE):
                    x, y = cell_screen_pos(col, row, cam_x, cam_y)
                    draw_tile(screen, world.get_block(col, row), col, row, x, y)


def draw_player(screen, player, cam_x, cam_y):
    x, y = cell_screen_pos(player.col, player.row, cam_x, cam_y)
    screen.blit(IMAGES[PLAYER], (x, y))


def draw_mining_progress(screen, mining, cam_x, cam_y, now):
    # Полоска прогресса над добываемым блоком
    if mining is None:
        return
    col, row, start_time, block = mining
    progress = min((now - start_time) / MINING_TIME[block], 1)
    x, y = cell_screen_pos(col, row, cam_x, cam_y)
    pygame.draw.rect(screen, COLOR_SELECT, (x, y, TILE_SIZE, TILE_SIZE), 2)
    pygame.draw.rect(screen, COLOR_PROGRESS_BG, (x, y - 6, TILE_SIZE, 5))
    pygame.draw.rect(screen, COLOR_PROGRESS, (x, y - 6, TILE_SIZE * progress, 5))


def draw_hud(screen, font, small_font, player, message):
    pygame.draw.rect(screen, COLOR_HUD, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
    inv = player.inventory
    text = "Инвентарь:   дерево: {}    камень: {}".format(inv["wood"], inv["stone"])
    screen.blit(font.render(text, True, COLOR_TEXT), (12, 8))

    # Два слота выбора блока, выбранный обведён жёлтым
    for i, (block, label) in enumerate([(WOOD, "1: дерево"), (STONE, "2: камень")]):
        rect = pygame.Rect(12 + i * 120, 38, 110, 26)
        color = COLOR_SELECT if block == player.selected_block else (90, 90, 90)
        pygame.draw.rect(screen, color, rect, 2)
        screen.blit(small_font.render(label, True, COLOR_TEXT), (rect.x + 8, rect.y + 4))

    hint = small_font.render(message, True, (200, 200, 200))
    screen.blit(hint, (SCREEN_WIDTH - hint.get_width() - 12, 42))


def draw_lines(screen, lines, start_y):
    # Строки по центру экрана. Строка: (шрифт, текст, цвет)
    y = start_y
    for font, text, color in lines:
        surf = font.render(text, True, color)
        screen.blit(surf, ((SCREEN_WIDTH - surf.get_width()) // 2, y))
        y += surf.get_height() + 14


def draw_start_screen(screen, big_font, font):
    screen.fill(COLOR_MENU_BG)
    lines = [
        (big_font, "Симулятор выживания: Разрушаемый мир", COLOR_TEXT),
        (font, "Вариант 24", (180, 200, 180)),
        (font, "", COLOR_TEXT),
        (font, "WASD - ходить", COLOR_TEXT),
        (font, "ЛКМ (зажать) - добыть соседний блок", COLOR_TEXT),
        (font, "ПКМ - поставить блок, 1 / 2 - выбрать блок", COLOR_TEXT),
        (font, "Esc - итоги и выход", COLOR_TEXT),
        (font, "", COLOR_TEXT),
        (font, "Enter - начать игру", COLOR_SELECT),
    ]
    draw_lines(screen, lines, 120)


def draw_exit_screen(screen, big_font, font, player):
    # Экран итогов поверх затемнённой игры
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_OVERLAY)
    screen.blit(overlay, (0, 0))

    inv = player.inventory
    lines = [
        (big_font, "Итоги игры", COLOR_SELECT),
        (font, "", COLOR_TEXT),
        (font, "Добыто блоков: {}".format(player.mined), COLOR_TEXT),
        (font, "Построено блоков: {}".format(player.placed), COLOR_TEXT),
        (font, "В инвентаре: дерево {}, камень {}".format(inv["wood"], inv["stone"]), COLOR_TEXT),
        (font, "", COLOR_TEXT),
        (font, "Enter - продолжить игру", (140, 230, 140)),
        (font, "Esc - выйти", (255, 150, 150)),
    ]
    draw_lines(screen, lines, 180)
