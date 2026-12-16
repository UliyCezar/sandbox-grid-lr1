# player.py
# Класс Player: состояние игрока (позиция, инвентарь, выбранный блок)
# и методы взаимодействия с миром: move, mine, place.

from constants import EMPTY, WOOD, STONE, BLOCK_NAMES


def is_neighbor(player_col, player_row, col, row):
    # Соседняя клетка: не дальше 1 клетки по столбцу и по строке,
    # диагонали тоже считаются соседними. Сама клетка игрока не соседняя.
    dc = abs(col - player_col)
    dr = abs(row - player_row)
    return (dc <= 1 and dr <= 1) and not (dc == 0 and dr == 0)


class Player:
    """Персонаж, который ходит по миру, добывает и ставит блоки."""

    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.inventory = {"wood": 0, "stone": 0}
        self.selected_block = WOOD
        # Статистика для экрана итогов
        self.mined = {"wood": 0, "stone": 0}
        self.placed = {"wood": 0, "stone": 0}

    def is_near(self, col, row):
        return is_neighbor(self.col, self.row, col, row)

    def move(self, world, dc, dr):
        # Пытаемся шагнуть на (dc, dr) от текущей клетки.
        # Возвращаем True, если шаг получился.
        new_col = self.col + dc
        new_row = self.row + dr
        if world.is_empty(new_col, new_row):
            self.col = new_col
            self.row = new_row
            return True
        return False

    def can_mine(self, world, col, row):
        # Добывать можно только соседний блок дерева или камня
        if not world.is_inside(col, row):
            return False
        if world.get_block(col, row) not in (WOOD, STONE):
            return False
        return self.is_near(col, row)

    def mine(self, world, col, row):
        # Добыча закончена: убираем блок из матрицы и кладём ресурс в инвентарь
        block = world.get_block(col, row)
        if block not in (WOOD, STONE):
            return False
        name = BLOCK_NAMES[block]
        world.set_block(col, row, EMPTY)
        self.inventory[name] += 1
        self.mined[name] += 1
        return True

    def place(self, world, col, row):
        # Ставим выбранный блок на соседнюю пустую клетку, если он есть в инвентаре.
        # Возвращаем пару (получилось ли, сообщение для игрока).
        name = BLOCK_NAMES[self.selected_block]
        if not self.is_near(col, row):
            return False, "Ставить можно только рядом с собой"
        if not world.is_empty(col, row):
            return False, "Клетка занята"
        if self.inventory[name] <= 0:
            return False, "Нет таких блоков в инвентаре"
        world.set_block(col, row, self.selected_block)
        self.inventory[name] -= 1
        self.placed[name] += 1
        return True, ""

    def select_block(self, block):
        self.selected_block = block

    def total_mined(self):
        return self.mined["wood"] + self.mined["stone"]

    def total_placed(self):
        return self.placed["wood"] + self.placed["stone"]
