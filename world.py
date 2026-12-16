# world.py
# Класс World хранит матрицу мира и отвечает за проверки клеток.

import random

from constants import WORLD_SIZE, EMPTY, WOOD, STONE


class World:
    """Блочный мир 50x50. Клетки хранятся в списке списков чисел: tiles[row][col]."""

    def __init__(self):
        self.size = WORLD_SIZE
        self.tiles = self.generate()

    def generate(self):
        # Случайно заполняем мир: примерно 15% дерево, 12% камень, остальное пусто
        tiles = []
        for row in range(self.size):
            line = []
            for col in range(self.size):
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
        # Проверка, что клетка находится внутри мира
        return 0 <= col < self.size and 0 <= row < self.size

    def get_block(self, col, row):
        return self.tiles[row][col]

    def set_block(self, col, row, block):
        self.tiles[row][col] = block

    def is_empty(self, col, row):
        return self.is_inside(col, row) and self.tiles[row][col] == EMPTY

    def find_start_position(self):
        # Ищем пустую клетку для старта игрока, начиная от центра мира
        center = self.size // 2
        for radius in range(self.size):
            for row in range(center - radius, center + radius + 1):
                for col in range(center - radius, center + radius + 1):
                    if self.is_empty(col, row):
                        return col, row
        return 0, 0

    def count_blocks(self):
        # Сколько клеток занято блоками (для отладки и статистики)
        count = 0
        for line in self.tiles:
            for block in line:
                if block != EMPTY:
                    count += 1
        return count
