# main.py
# Лабораторная работа 1. Вариант 24.
# "Симулятор выживания: Разрушаемый мир" (Sandbox Grid)
#
# Управление:
#   W A S D      - ходить по свободным клеткам
#   ЛКМ (зажать) - добывать соседний блок дерева или камня
#   ПКМ          - поставить выбранный блок на соседнюю пустую клетку
#   1 / 2        - выбрать блок для постройки (1 - дерево, 2 - камень)
#   C            - показать или скрыть границы чанков
#   Esc          - экран выхода с итогами (Enter - продолжить, Esc или Q - выйти)

import sys

import pygame

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, MOVE_DELAY, WINDOW_TITLE,
    WOOD, STONE, MINING_TIME,
)
from world import World
from player import Player
import render


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()
    font = render.load_font(22)
    small_font = render.load_font(16)
    big_font = render.load_font(32, bold=True)
    render.load_images()

    world = World()
    start_col, start_row = world.find_start_position()
    player = Player(start_col, start_row)

    # Состояния игры: "menu" - стартовый экран, "game" - игра, "exit" - экран выхода
    state = "menu"
    show_chunks = False
    mining = None           # (col, row, время начала, тип блока) или None
    message = ""            # подсказка в HUD
    message_until = 0
    last_move_time = 0
    play_time = 0           # сколько миллисекунд шла игра
    last_tick = pygame.time.get_ticks()

    running = True
    while running:
        now = pygame.time.get_ticks()
        # Время игры считаем только пока идёт игра
        if state == "game":
            play_time += now - last_tick
        last_tick = now

        # 1. Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if state == "menu":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        state = "game"
                    elif event.key == pygame.K_ESCAPE:
                        running = False

                elif state == "game":
                    if event.key == pygame.K_ESCAPE:
                        state = "exit"      # показываем экран выхода с итогами
                        mining = None
                    elif event.key == pygame.K_1:
                        player.select_block(WOOD)
                    elif event.key == pygame.K_2:
                        player.select_block(STONE)
                    elif event.key == pygame.K_c:
                        show_chunks = not show_chunks

                elif state == "exit":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        state = "game"
                    elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                        running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and state == "game":
                cam_x, cam_y = render.get_camera(player)
                cell = render.screen_to_cell(world, event.pos[0], event.pos[1], cam_x, cam_y)
                if cell is None:
                    continue
                col, row = cell

                if event.button == 1:
                    # ЛКМ: начинаем добычу соседнего блока
                    if player.can_mine(world, col, row):
                        mining = (col, row, now, world.get_block(col, row))
                    elif world.get_block(col, row) != 0 and not player.is_near(col, row):
                        message = "Слишком далеко, подойдите ближе"
                        message_until = now + 1500

                elif event.button == 3:
                    # ПКМ: ставим выбранный блок
                    ok, text = player.place(world, col, row)
                    if not ok:
                        message = text
                        message_until = now + 1500

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mining = None   # отпустили кнопку до конца добычи - отмена

        if state == "game":
            # 2. Движение на WASD. Клавишу можно держать, шаг раз в MOVE_DELAY мс
            keys = pygame.key.get_pressed()
            if now - last_move_time >= MOVE_DELAY:
                dc, dr = 0, 0
                if keys[pygame.K_w]:
                    dr = -1
                elif keys[pygame.K_s]:
                    dr = 1
                elif keys[pygame.K_a]:
                    dc = -1
                elif keys[pygame.K_d]:
                    dc = 1
                if dc != 0 or dr != 0:
                    if player.move(world, dc, dr):
                        mining = None   # игрок отошёл - добыча отменяется
                    last_move_time = now

            # 3. Проверка добычи
            if mining is not None:
                col, row, start_time, block = mining
                cam_x, cam_y = render.get_camera(player)
                mouse_cell = render.screen_to_cell(world, *pygame.mouse.get_pos(), cam_x, cam_y)
                if not pygame.mouse.get_pressed()[0] or mouse_cell != (col, row):
                    mining = None   # кнопку отпустили или увели мышь с блока
                elif now - start_time >= MINING_TIME[block]:
                    player.mine(world, col, row)
                    mining = None

        # 4. Отрисовка
        if state == "menu":
            render.draw_start_screen(screen, big_font, font)
        else:
            if now > message_until:
                message = ""
            render.draw_game(screen, font, small_font, world, player, mining,
                             show_chunks, message, now)
            if state == "exit":
                render.draw_exit_screen(screen, big_font, font, player, play_time // 1000)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
