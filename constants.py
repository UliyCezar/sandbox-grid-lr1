# constants.py
# Все настройки игры в одном месте.

TILE_SIZE = 32       # размер клетки в пикселях
WORLD_SIZE = 50      # мир 50x50 клеток
CHUNK_SIZE = 10      # чанк 10x10 клеток

HUD_HEIGHT = 70      # высота панели сверху
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 670  # 600 пикселей поля + HUD
FPS = 60

# Типы блоков в матрице мира
EMPTY = 0
WOOD = 1
STONE = 2
EMPTY_DARK = 3       # тёмная трава для шахматного фона
PLAYER = 4           # картинка игрока

BLOCK_NAMES = {WOOD: "wood", STONE: "stone"}
MINING_TIME = {WOOD: 1000, STONE: 2000}   # время добычи, миллисекунды

FONT_NAME = "arial"

COLOR_GRID = (60, 110, 45)
COLOR_HUD = (30, 30, 35)
COLOR_TEXT = (240, 240, 240)
COLOR_SELECT = (255, 220, 60)
COLOR_PROGRESS_BG = (40, 40, 40)
COLOR_PROGRESS = (255, 200, 40)
COLOR_MENU_BG = (25, 40, 30)
COLOR_OVERLAY = (0, 0, 0, 170)
