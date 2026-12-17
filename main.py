# main.py
# Лабораторная работа 1. Вариант 24. Sandbox Grid.
#
# Управление:
#   W A S D  - ходить
#   ЛКМ      - зажать на соседнем блоке, чтобы добыть его
#   ПКМ      - поставить выбранный блок
#   1 / 2    - выбрать дерево или камень
#   Esc      - итоги игры

import sys

import pygame

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WOOD, STONE, MINING_TIME,
)
from world import World
from player import Player
import render

HINT = "WASD - ходить, ЛКМ - ломать, ПКМ - ставить"


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Sandbox Grid - Разрушаемый мир")
    clock = pygame.time.Clock()
    font = render.load_font(22)
    small_font = render.load_font(16)
    big_font = render.load_font(32, bold=True)
    render.load_images()

    world = World()
    start_col, start_row = world.find_start_position()
    player = Player(start_col, start_row)

    state = "menu"     # menu - старт, game - игра, exit - итоги
    mining = None      # (col, row, время начала, тип блока)
    running = True

    while running:
        now = pygame.time.get_ticks()
        cam_x, cam_y = render.get_camera(player)

        # 1. События
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if state == "menu" and event.key == pygame.K_RETURN:
                    state = "game"
                elif state == "game":
                    if event.key == pygame.K_w:
                        player.move(world, 0, -1)
                    elif event.key == pygame.K_s:
                        player.move(world, 0, 1)
                    elif event.key == pygame.K_a:
                        player.move(world, -1, 0)
                    elif event.key == pygame.K_d:
                        player.move(world, 1, 0)
                    elif event.key == pygame.K_1:
                        player.selected_block = WOOD
                    elif event.key == pygame.K_2:
                        player.selected_block = STONE
                    elif event.key == pygame.K_ESCAPE:
                        state = "exit"
                    mining = None   # после любого действия добыча начинается заново
                elif state == "exit":
                    if event.key == pygame.K_RETURN:
                        state = "game"
                    elif event.key == pygame.K_ESCAPE:
                        running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and state == "game":
                cell = render.screen_to_cell(world, event.pos[0], event.pos[1], cam_x, cam_y)
                if cell is None:
                    continue
                col, row = cell
                if event.button == 1 and player.can_mine(world, col, row):
                    mining = (col, row, now, world.get_block(col, row))
                elif event.button == 3:
                    player.place(world, col, row)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                mining = None   # отпустили кнопку - добыча отменяется

        # 2. Проверка добычи
        if mining is not None and state == "game":
            col, row, start_time, block = mining
            mouse_cell = render.screen_to_cell(world, *pygame.mouse.get_pos(), cam_x, cam_y)
            if not pygame.mouse.get_pressed()[0] or mouse_cell != (col, row):
                mining = None
            elif now - start_time >= MINING_TIME[block]:
                player.mine(world, col, row)
                mining = None

        # 3. Отрисовка
        if state == "menu":
            render.draw_start_screen(screen, big_font, font)
        else:
            screen.fill((0, 0, 0))
            render.draw_world(screen, world, cam_x, cam_y)
            render.draw_player(screen, player, cam_x, cam_y)
            render.draw_mining_progress(screen, mining, cam_x, cam_y, now)
            render.draw_hud(screen, font, small_font, player, HINT)
            if state == "exit":
                render.draw_exit_screen(screen, big_font, font, player)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
