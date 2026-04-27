# -*- coding: utf-8 -*-
"""
坦克大战游戏配置文件
"""
import os

# 游戏基础配置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 40
FPS = 60
GAME_TITLE = "坦克大战"

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
BROWN = (139, 69, 19)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

# 坦克类型配置
TANK_TYPES = {
    "basic": {
        "name": "基础坦克",
        "speed": 3,
        "health": 3,
        "damage": 1,
        "fire_rate": 500,
        "bullet_speed": 6,
        "color": GREEN,
        "description": "平衡型坦克，适合新手"
    },
    "fast": {
        "name": "高速坦克",
        "speed": 5,
        "health": 2,
        "damage": 1,
        "fire_rate": 400,
        "bullet_speed": 8,
        "color": CYAN,
        "description": "速度快但血量低，适合游击战"
    },
    "heavy": {
        "name": "重型坦克",
        "speed": 2,
        "health": 5,
        "damage": 2,
        "fire_rate": 800,
        "bullet_speed": 5,
        "color": ORANGE,
        "description": "速度慢但血量高，伤害大"
    },
    "sniper": {
        "name": "狙击坦克",
        "speed": 3,
        "health": 2,
        "damage": 3,
        "fire_rate": 1000,
        "bullet_speed": 10,
        "color": PURPLE,
        "description": "伤害高，子弹速度快，但射击间隔长"
    }
}

# 敌人配置
ENEMY_TYPES = {
    "normal": {
        "name": "普通敌人",
        "speed": 2,
        "health": 1,
        "damage": 1,
        "fire_rate": 1500,
        "bullet_speed": 4,
        "color": RED,
        "ai_type": "random"
    },
    "tracker": {
        "name": "追踪敌人",
        "speed": 2.5,
        "health": 1,
        "damage": 1,
        "fire_rate": 1200,
        "bullet_speed": 5,
        "color": PINK,
        "ai_type": "track"
    },
    "tough": {
        "name": "坚固敌人",
        "speed": 1.5,
        "health": 3,
        "damage": 1,
        "fire_rate": 2000,
        "bullet_speed": 4,
        "color": BROWN,
        "ai_type": "random"
    }
}

# Boss配置
BOSS_TYPES = {
    "level1": {
        "name": "初级Boss",
        "speed": 1.5,
        "health": 10,
        "damage": 2,
        "fire_rate": 800,
        "bullet_speed": 5,
        "color": RED,
        "ai_type": "boss",
        "special_ability": "快速射击"
    },
    "level2": {
        "name": "中级Boss",
        "speed": 2,
        "health": 15,
        "damage": 2,
        "fire_rate": 600,
        "bullet_speed": 6,
        "color": ORANGE,
        "ai_type": "boss",
        "special_ability": "多重射击"
    },
    "level3": {
        "name": "高级Boss",
        "speed": 2.5,
        "health": 20,
        "damage": 3,
        "fire_rate": 500,
        "bullet_speed": 7,
        "color": PURPLE,
        "ai_type": "boss",
        "special_ability": "追踪导弹"
    }
}

# 墙壁类型
WALL_TYPES = {
    "brick": {
        "name": "砖墙",
        "health": 1,
        "color": BROWN,
        "destructible": True
    },
    "steel": {
        "name": "钢墙",
        "health": 999,
        "color": LIGHT_GRAY,
        "destructible": False
    },
    "water": {
        "name": "水域",
        "health": 999,
        "color": BLUE,
        "destructible": False,
        "block_movement": True,
        "block_bullet": False
    },
    "grass": {
        "name": "草丛",
        "health": 999,
        "color": GREEN,
        "destructible": False,
        "block_movement": False,
        "block_bullet": False,
        "hiding": True
    }
}

# 关卡配置
LEVELS = [
    {
        "id": 1,
        "name": "第一关：初次交锋",
        "enemy_count": 5,
        "enemy_types": ["normal"],
        "boss_type": "level1",
        "map_file": "level1.txt"
    },
    {
        "id": 2,
        "name": "第二关：追击战",
        "enemy_count": 7,
        "enemy_types": ["normal", "tracker"],
        "boss_type": "level2",
        "map_file": "level2.txt"
    },
    {
        "id": 3,
        "name": "第三关：最终决战",
        "enemy_count": 10,
        "enemy_types": ["normal", "tracker", "tough"],
        "boss_type": "level3",
        "map_file": "level3.txt"
    }
]

# 玩家配置
PLAYER_INITIAL_LIVES = 3
PLAYER_SPAWN_POSITION = (SCREEN_WIDTH // 2 - TILE_SIZE, SCREEN_HEIGHT - TILE_SIZE * 2)

# 基地配置
BASE_POSITION = (SCREEN_WIDTH // 2 - TILE_SIZE // 2, SCREEN_HEIGHT - TILE_SIZE)

# 路径配置
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
TANKS_DIR = os.path.join(ASSETS_DIR, "tanks")
BULLETS_DIR = os.path.join(ASSETS_DIR, "bullets")
WALLS_DIR = os.path.join(ASSETS_DIR, "walls")
MAPS_DIR = os.path.join(ASSETS_DIR, "maps")
UI_DIR = os.path.join(ASSETS_DIR, "ui")

# 确保目录存在
for directory in [ASSETS_DIR, TANKS_DIR, BULLETS_DIR, WALLS_DIR, MAPS_DIR, UI_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

# 字体配置
FONT_SIZE_TITLE = 48
FONT_SIZE_SUBTITLE = 36
FONT_SIZE_NORMAL = 24
FONT_SIZE_SMALL = 18

# 游戏状态
STATE_MENU = "menu"
STATE_LEVEL_SELECT = "level_select"
STATE_TANK_SELECT = "tank_select"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"
STATE_WAITING_BOSS = "waiting_boss"
