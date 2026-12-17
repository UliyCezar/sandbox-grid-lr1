# world.py
# Класс World: матрица мира 50x50.

import random

from constants import WORLD_SIZE, EMPTY, WOOD, STONE


class World:
    """Мир хранится в списке списков: tiles[row][col]. 0 - пусто, 1 - дерево, 2 - камень."""

    def __init__(self, tiles=None):
        # Если матрица передана из сохранения, берём её, иначе создаём новую
        if tiles is None:
            self.tiles = self.generate()
        else:
            self.tiles = tiles

    def generate(self):
        # Случайный мир: около 15% дерево, 12% камень, остальное пусто
        tiles = []
        for row in range(WORLD_SIZE):
            line = []
            for col in range(WORLD_SIZE):
                r = random.random()
                if r < 0.15:
                    line.append(WOOD)
                elif r < 0.27:
                    line.append(STONE)
                else:
                    line.append(EMPTY)
            tiles.append(line)
        return tiles

    def is_inside(self, col, row):
        return 0 <= col < WORLD_SIZE and 0 <= row < WORLD_SIZE

    def get_block(self, col, row):
        return self.tiles[row][col]

    def set_block(self, col, row, block):
        self.tiles[row][col] = block

    def is_empty(self, col, row):
        return self.is_inside(col, row) and self.tiles[row][col] == EMPTY

    def find_start_position(self):
        # Ищем пустую клетку рядом с центром мира
        for radius in range(WORLD_SIZE):
            for row in range(25 - radius, 25 + radius + 1):
                for col in range(25 - radius, 25 + radius + 1):
                    if self.is_empty(col, row):
                        return col, row
