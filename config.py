# -*- coding: utf-8 -*-
# 游戏配置文件
# 包含所有常量和配置参数

# 屏幕设置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
TITLE = "细胞吞噬进化 - Cell Evolution"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
GRAY = (128, 128, 128)
CYAN = (0, 255, 255)
DARK_GREEN = (0, 100, 0)
GOLD = (255, 215, 0)

# 玩家初始设置
PLAYER_START_SIZE = 30
PLAYER_START_SPEED = 3.0
PLAYER_MAX_SPEED = 8.0
PLAYER_MIN_SIZE = 10
PLAYER_MAX_SIZE = 200

# 大小增长比例
SIZE_GROWTH_RATIO = 0.15  # 吞噬细胞后增加的大小比例
SIZE_DECAY_RATE = 0.001  # 持续减小的速率

# 敌人设置
SMALL_CELL_MIN_SIZE = 5
SMALL_CELL_MAX_SIZE = 25
MEDIUM_CELL_MIN_SIZE = 26
MEDIUM_CELL_MAX_SIZE = 80
LARGE_CELL_MIN_SIZE = 81
LARGE_CELL_MAX_SIZE = 150

# 敌人数量
MAX_SMALL_CELLS = 50
MAX_MEDIUM_CELLS = 20
MAX_LARGE_CELLS = 10
MAX_VIRUSES = 5

# 敌人速度
SMALL_CELL_SPEED = 1.5
MEDIUM_CELL_SPEED = 1.0
LARGE_CELL_SPEED = 0.6
VIRUS_SPEED = 2.0

# 技能设置
SKILL_SPLIT_COOLDOWN = 5.0  # 分裂冷却时间（秒）
SKILL_SPEED_BOOST_COOLDOWN = 8.0  # 加速冷却时间
SKILL_SPEED_BOOST_DURATION = 3.0  # 加速持续时间
SKILL_SPEED_BOOST_MULTIPLIER = 1.8  # 加速倍数

# 分裂设置
SPLIT_MIN_SIZE = 50  # 最小分裂大小
SPLIT_CELLS = 2  # 分裂成多少个细胞
SPLIT_REUNITE_TIME = 8.0  # 重新聚合时间

# 进化系统
EVOLUTION_LEVELS = [
    {"level": 1, "name": "初级细胞", "min_size": 10, "color": GREEN, "speed_bonus": 0},
    {"level": 2, "name": "成长细胞", "min_size": 40, "color": CYAN, "speed_bonus": 0.3},
    {"level": 3, "name": "成熟细胞", "min_size": 70, "color": BLUE, "speed_bonus": 0.5},
    {"level": 4, "name": "精英细胞", "min_size": 100, "color": PURPLE, "speed_bonus": 0.7},
    {"level": 5, "name": "霸主细胞", "min_size": 130, "color": GOLD, "speed_bonus": 1.0},
]

# 分数设置
SCORE_SMALL_CELL = 10
SCORE_MEDIUM_CELL = 30
SCORE_LARGE_CELL = 100
SCORE_VIRUS = 50

# 病毒伤害
VIRUS_DAMAGE_RATIO = 0.3  # 碰到病毒损失的大小比例

# 排行榜
LEADERBOARD_FILE = "leaderboard.json"
LEADERBOARD_MAX_ENTRIES = 10

# 背景粒子
BACKGROUND_PARTICLES = 30

# 特效
EFFECT_DURATION = 1.0  # 特效持续时间
