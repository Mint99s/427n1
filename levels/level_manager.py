# -*- coding: utf-8 -*-
"""
关卡管理器
负责加载地图、管理关卡进度等
"""
import pygame
import os
import random
from config import (
    MAPS_DIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT,
    LEVELS, ENEMY_TYPES, BOSS_TYPES, BASE_POSITION
)
from game_objects.wall import Wall, Base
from game_objects.enemy import Enemy, Boss


class LevelManager:
    """关卡管理器"""
    
    def __init__(self):
        """初始化关卡管理器"""
        self.current_level = 0
        self.unlocked_levels = [1]  # 初始解锁第一关
        self.level_data = LEVELS
        
        # 游戏对象组
        self.walls = pygame.sprite.Group()
        self.brick_walls = pygame.sprite.Group()  # 可破坏的砖墙
        self.enemies = pygame.sprite.Group()
        self.base = None
        
        # 敌人出生点
        self.enemy_spawn_points = []
        
        # 关卡状态
        self.enemies_remaining = 0
        self.boss_spawned = False
        self.boss = None
    
    def load_level(self, level_id):
        """
        加载关卡
        
        参数:
            level_id: 关卡ID（从1开始）
        
        返回:
            bool: 是否成功加载
        """
        # 清理现有数据
        self.walls.empty()
        self.brick_walls.empty()
        self.enemies.empty()
        self.enemy_spawn_points = []
        self.boss_spawned = False
        self.boss = None
        
        # 查找关卡数据
        level_info = None
        for level in self.level_data:
            if level["id"] == level_id:
                level_info = level
                break
        
        if not level_info:
            return False
        
        self.current_level = level_id
        self.enemies_remaining = level_info["enemy_count"]
        
        # 加载地图
        map_file = os.path.join(MAPS_DIR, level_info["map_file"])
        if not self._load_map(map_file):
            return False
        
        return True
    
    def _load_map(self, map_file):
        """
        从文件加载地图
        
        参数:
            map_file: 地图文件路径
        
        返回:
            bool: 是否成功加载
        """
        if not os.path.exists(map_file):
            return False
        
        with open(map_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 清理空白行
        lines = [line.strip() for line in lines if line.strip()]
        
        # 计算地图偏移（居中显示）
        map_width = len(lines[0]) * TILE_SIZE if lines else SCREEN_WIDTH
        map_height = len(lines) * TILE_SIZE
        offset_x = (SCREEN_WIDTH - map_width) // 2
        offset_y = (SCREEN_HEIGHT - map_height) // 2
        
        # 解析每一行
        for row, line in enumerate(lines):
            for col, char in enumerate(line):
                x = offset_x + col * TILE_SIZE
                y = offset_y + row * TILE_SIZE
                
                if char == '0':
                    # 空地，跳过
                    continue
                elif char == '1':
                    # 砖墙
                    wall = Wall(x, y, "brick")
                    self.walls.add(wall)
                    self.brick_walls.add(wall)
                elif char == '2':
                    # 钢墙
                    wall = Wall(x, y, "steel")
                    self.walls.add(wall)
                elif char == '3':
                    # 水域
                    wall = Wall(x, y, "water")
                    self.walls.add(wall)
                elif char == '4':
                    # 草丛
                    wall = Wall(x, y, "grass")
                    self.walls.add(wall)
                elif char == 'B':
                    # 基地
                    self.base = Base(x, y)
                    self.walls.add(self.base)
                elif char == 'P':
                    # 玩家出生点（存储起来供游戏使用）
                    self.player_spawn = (x, y)
                elif char == 'E':
                    # 敌人出生点
                    self.enemy_spawn_points.append((x, y))
        
        # 确保基地位置正确
        if not self.base:
            # 使用默认基地位置
            base_x, base_y = BASE_POSITION
            self.base = Base(base_x, base_y)
            self.walls.add(self.base)
        
        # 确保有敌人出生点
        if not self.enemy_spawn_points:
            # 添加默认出生点
            self.enemy_spawn_points = [
                (TILE_SIZE, TILE_SIZE),
                (SCREEN_WIDTH - TILE_SIZE * 2, TILE_SIZE),
                (SCREEN_WIDTH // 2 - TILE_SIZE // 2, TILE_SIZE)
            ]
        
        # 确保有玩家出生点
        if not hasattr(self, 'player_spawn'):
            self.player_spawn = (
                SCREEN_WIDTH // 2 - TILE_SIZE,
                SCREEN_HEIGHT - TILE_SIZE * 2
            )
        
        return True
    
    def spawn_enemy(self):
        """
        生成一个敌人
        
        返回:
            Enemy: 新生成的敌人（如果还有剩余）
            None: 如果已经生成了所有敌人
        """
        if self.enemies_remaining <= 0:
            return None
        
        # 检查是否有可用的出生点
        if not self.enemy_spawn_points:
            return None
        
        # 选择一个出生点
        spawn_point = random.choice(self.enemy_spawn_points)
        
        # 检查出生点是否被占用
        for enemy in self.enemies:
            if abs(enemy.rect.x - spawn_point[0]) < TILE_SIZE and \
               abs(enemy.rect.y - spawn_point[1]) < TILE_SIZE:
                return None
        
        # 选择敌人类型
        level_info = None
        for level in self.level_data:
            if level["id"] == self.current_level:
                level_info = level
                break
        
        if level_info and level_info["enemy_types"]:
            enemy_type = random.choice(level_info["enemy_types"])
        else:
            enemy_type = "normal"
        
        # 创建敌人
        enemy = Enemy(spawn_point[0], spawn_point[1], enemy_type)
        self.enemies.add(enemy)
        self.enemies_remaining -= 1
        
        return enemy
    
    def spawn_boss(self):
        """
        生成Boss
        
        返回:
            Boss: 新生成的Boss
        """
        if self.boss_spawned:
            return None
        
        # 查找关卡信息
        level_info = None
        for level in self.level_data:
            if level["id"] == self.current_level:
                level_info = level
                break
        
        if not level_info:
            return None
        
        # 在屏幕顶部中央生成Boss
        boss_x = SCREEN_WIDTH // 2 - TILE_SIZE // 2
        boss_y = TILE_SIZE  # 顶部
        
        # 创建Boss
        self.boss = Boss(boss_x, boss_y, level_info["boss_type"])
        self.enemies.add(self.boss)
        self.boss_spawned = True
        
        return self.boss
    
    def is_level_complete(self):
        """
        检查关卡是否完成
        
        返回:
            bool: 是否击败了Boss
        """
        # 检查Boss是否已被击败
        if self.boss_spawned and self.boss and not self.boss.alive():
            return True
        
        return False
    
    def unlock_next_level(self):
        """解锁下一关"""
        next_level = self.current_level + 1
        if next_level not in self.unlocked_levels and next_level <= len(self.level_data):
            self.unlocked_levels.append(next_level)
    
    def get_level_info(self, level_id=None):
        """
        获取关卡信息
        
        参数:
            level_id: 关卡ID，如果为None则返回当前关卡
        
        返回:
            dict: 关卡信息
        """
        if level_id is None:
            level_id = self.current_level
        
        for level in self.level_data:
            if level["id"] == level_id:
                return level
        
        return None
    
    def get_all_levels(self):
        """
        获取所有关卡信息
        
        返回:
            list: 关卡信息列表
        """
        return self.level_data
    
    def draw(self, screen, draw_grass_on_top=False):
        """
        绘制地图
        
        参数:
            screen: 屏幕表面
            draw_grass_on_top: 是否在顶层绘制草丛（用于遮挡坦克）
        """
        for wall in self.walls:
            # 草丛特殊处理
            if hasattr(wall, 'hiding') and wall.hiding:
                if draw_grass_on_top:
                    wall.draw(screen)
            else:
                wall.draw(screen)
