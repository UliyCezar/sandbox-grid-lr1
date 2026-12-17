# player.py
# Класс Player: позиция, инвентарь, выбранный блок.

from constants import EMPTY, WOOD, STONE, BLOCK_NAMES


class Player:
    """Игрок ходит по миру, добывает и ставит блоки."""

    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.inventory = {"wood": 0, "stone": 0}
        self.selected_block = WOOD
        self.mined = 0     # сколько блоков добыто
        self.placed = 0    # сколько блоков построено

    def is_near(self, col, row):
        # Соседняя клетка, включая диагонали, но не клетка самого игрока
        dc = abs(col - self.col)
        dr = abs(row - self.row)
        return dc <= 1 and dr <= 1 and (dc, dr) != (0, 0)

    def move(self, world, dc, dr):
        # Шаг на соседнюю клетку, если она пустая
        if world.is_empty(self.col + dc, self.row + dr):
            self.col += dc
            self.row += dr

    def can_mine(self, world, col, row):
        # Добывать можно соседний блок дерева или камня
        block = world.get_block(col, row)
        return self.is_near(col, row) and block in (WOOD, STONE)

    def mine(self, world, col, row):
        # Блок исчезает, ресурс попадает в инвентарь
        name = BLOCK_NAMES[world.get_block(col, row)]
        world.set_block(col, row, EMPTY)
        self.inventory[name] += 1
        self.mined += 1

    def place(self, world, col, row):
        # Ставим выбранный блок на соседнюю пустую клетку, если он есть в инвентаре
        name = BLOCK_NAMES[self.selected_block]
        if self.is_near(col, row) and world.is_empty(col, row) and self.inventory[name] > 0:
            world.set_block(col, row, self.selected_block)
            self.inventory[name] -= 1
            self.placed += 1
