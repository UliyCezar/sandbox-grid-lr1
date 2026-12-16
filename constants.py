# constants.py
# Все настройки игры собраны в одном файле, чтобы их было легко найти и поменять.

# Размеры мира и клеток
TILE_SIZE = 32          # размер одной клетки (тайла) в пикселях
WORLD_SIZE = 50         # мир 50x50 клеток
CHUNK_SIZE = 10         # чанк 10x10 клеток, значит в мире 5x5 чанков

# Размеры окна
HUD_HEIGHT = 70         # высота панели с инвентарём сверху
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 670     # 600 пикселей игрового поля + HUD
FPS = 60
MOVE_DELAY = 140        # задержка между шагами при зажатой клавише, миллисекунды

WINDOW_TITLE = "Sandbox Grid - Разрушаемый мир"

PLAYER = 4

# Типы блоков в матрице мира
EMPTY = 0
WOOD = 1
STONE = 2
EMPTY_DARK = 3

# Какой ресурс в инвентаре даёт каждый блок
BLOCK_NAMES = {WOOD: "wood", STONE: "stone"}
# Сколько миллисекунд нужно добывать блок
MINING_TIME = {WOOD: 1000, STONE: 2000}

# Шрифты: перебираем по списку и берём первый, который есть в системе.
# На Windows обычно есть arial, на Linux dejavusans.
FONT_NAME = "arial"

# Цвета
COLOR_GRASS = (86, 152, 64)
COLOR_GRID = (60, 110, 45)
COLOR_HUD = (30, 30, 35)
COLOR_TEXT = (240, 240, 240)
COLOR_SELECT = (255, 220, 60)
COLOR_CHUNK = (255, 255, 255)
COLOR_PROGRESS_BG = (40, 40, 40)
COLOR_PROGRESS = (255, 200, 40)
COLOR_MENU_BG = (25, 40, 30)
COLOR_OVERLAY = (0, 0, 0, 170)   # полупрозрачное затемнение для экрана выхода