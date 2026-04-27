# -*- coding: utf-8 -*-
"""
坦克基类
"""
import pygame
import os
import time
from config import (
    TANKS_DIR, TILE_SIZE, SCREEN_WIDTH, SCREEN_HEIGHT,
    TANK_TYPES, ENEMY_TYPES, BOSS_TYPES
)
from game_objects.bullet import Bullet


class Tank(pygame.sprite.Sprite):
    """坦克基类"""
    
    def __init__(self, x, y, tank_type="basic", is_player=False, tank_info=None):
        """
        初始化坦克
        
        参数:
            x: 初始X坐标
            y: 初始Y坐标
            tank_type: 坦克类型
            is_player: 是否是玩家坦克
            tank_info: 坦克配置信息（可选，用于自定义配置）
        """
        super().__init__()
        
        self.is_player = is_player
        self.tank_type = tank_type
        
        # 获取坦克配置
        if tank_info is None:
            if is_player:
                self.tank_info = TANK_TYPES.get(tank_type, TANK_TYPES["basic"])
            else:
                self.tank_info = ENEMY_TYPES.get(tank_type, ENEMY_TYPES["normal"])
        else:
            self.tank_info = tank_info
        
        # 坦克属性
        self.speed = self.tank_info["speed"]
        self.max_health = self.tank_info["health"]
        self.health = self.max_health
        self.damage = self.tank_info["damage"]
        self.fire_rate = self.tank_info["fire_rate"]
        self.bullet_speed = self.tank_info["bullet_speed"]
        self.color = self.tank_info["color"]
        
        # 方向 (0=上, 1=右, 2=下, 3=左)
        self.direction = 0
        self.previous_direction = 0
        
        # 射击冷却
        self.last_shot_time = 0
        
        # 移动状态
        self.is_moving = False
        self.move_direction = None
        
        # 无敌状态
        self.invincible = False
        self.invincible_time = 0
        
        # 加载图像
        self.images = {}
        self._load_images()
        
        # 设置初始位置
        self.image = self.images[self.direction]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 碰撞矩形（用于精确碰撞检测）
        self.collision_rect = pygame.Rect(
            self.rect.x + 4,
            self.rect.y + 4,
            self.rect.width - 8,
            self.rect.height - 8
        )
    
    def _load_images(self):
        """加载坦克图像"""
        # 确定图像文件名前缀
        if hasattr(self, 'is_boss') and self.is_boss:
            prefix = "boss"
        elif self.is_player:
            prefix = "player"
        else:
            prefix = "enemy"
        
        # 加载4个方向的图像
        for direction in range(4):
            filename = f"{prefix}_{self.tank_type}_{direction}.png"
            filepath = os.path.join(TANKS_DIR, filename)
            
            if os.path.exists(filepath):
                self.images[direction] = pygame.image.load(filepath).convert_alpha()
            else:
                # 如果图像不存在，创建默认图像
                self.images[direction] = self._create_default_image(direction)
    
    def _create_default_image(self, direction):
        """
        创建默认坦克图像
        
        参数:
            direction: 坦克朝向
        
        返回:
            Surface: 坦克图像
        """
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        
        # 坦克尺寸
        tank_width = TILE_SIZE - 8
        tank_height = TILE_SIZE - 8
        offset_x = (TILE_SIZE - tank_width) // 2
        offset_y = (TILE_SIZE - tank_height) // 2
        
        # 履带
        track_width = 8
        pygame.draw.rect(surface, (64, 64, 64),
                        (offset_x, offset_y, track_width, tank_height))
        pygame.draw.rect(surface, (64, 64, 64),
                        (offset_x + tank_width - track_width, offset_y, track_width, tank_height))
        
        # 坦克主体
        body_x = offset_x + track_width
        body_width = tank_width - track_width * 2
        pygame.draw.rect(surface, self.color,
                        (body_x, offset_y + 4, body_width, tank_height - 8))
        
        # 炮塔
        turret_radius = (body_width - 4) // 2
        turret_center_x = body_x + body_width // 2
        turret_center_y = offset_y + tank_height // 2
        pygame.draw.circle(surface, self.color,
                          (turret_center_x, turret_center_y), turret_radius)
        pygame.draw.circle(surface, (0, 0, 0),
                          (turret_center_x, turret_center_y), turret_radius, 2)
        
        # 炮管
        barrel_width = 6
        barrel_length = TILE_SIZE // 2
        
        if direction == 0:  # 上
            barrel_rect = pygame.Rect(
                turret_center_x - barrel_width // 2,
                offset_y,
                barrel_width,
                barrel_length
            )
        elif direction == 1:  # 右
            barrel_rect = pygame.Rect(
                turret_center_x,
                turret_center_y - barrel_width // 2,
                barrel_length,
                barrel_width
            )
        elif direction == 2:  # 下
            barrel_rect = pygame.Rect(
                turret_center_x - barrel_width // 2,
                turret_center_y,
                barrel_width,
                barrel_length
            )
        else:  # 左
            barrel_rect = pygame.Rect(
                offset_x + track_width,
                turret_center_y - barrel_width // 2,
                barrel_length,
                barrel_width
            )
        
        pygame.draw.rect(surface, (64, 64, 64), barrel_rect)
        pygame.draw.rect(surface, (0, 0, 0), barrel_rect, 1)
        
        return surface
    
    def set_direction(self, direction):
        """
        设置坦克方向
        
        参数:
            direction: 新方向
        """
        self.previous_direction = self.direction
        self.direction = direction
        self.image = self.images[direction]
    
    def move(self, direction, walls, other_tanks):
        """
        移动坦克
        
        参数:
            direction: 移动方向
            walls: 墙壁精灵组
            other_tanks: 其他坦克精灵组
        
        返回:
            bool: 是否成功移动
        """
        # 设置方向
        self.set_direction(direction)
        
        # 计算新位置
        new_x = self.rect.x
        new_y = self.rect.y
        
        if direction == 0:  # 上
            new_y -= self.speed
        elif direction == 1:  # 右
            new_x += self.speed
        elif direction == 2:  # 下
            new_y += self.speed
        else:  # 左
            new_x -= self.speed
        
        # 保存旧位置
        old_x, old_y = self.rect.x, self.rect.y
        
        # 临时设置新位置进行碰撞检测
        self.rect.x = new_x
        self.rect.y = new_y
        self._update_collision_rect()
        
        # 检查碰撞
        can_move = True
        
        # 检查屏幕边界
        if (self.rect.left < 0 or self.rect.right > SCREEN_WIDTH or
            self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT):
            can_move = False
        
        # 检查与墙壁的碰撞
        if can_move:
            # 只检查阻挡移动的墙壁
            for wall in walls:
                if hasattr(wall, 'block_movement') and not wall.block_movement:
                    continue  # 跳过草丛等不阻挡移动的墙壁
                
                if self.collision_rect.colliderect(wall.rect):
                    can_move = False
                    break
        
        # 检查与其他坦克的碰撞
        if can_move and other_tanks:
            for tank in other_tanks:
                if tank is not self and self.collision_rect.colliderect(tank.rect):
                    can_move = False
                    break
        
        # 如果不能移动，恢复旧位置
        if not can_move:
            self.rect.x = old_x
            self.rect.y = old_y
            self._update_collision_rect()
        
        return can_move
    
    def _update_collision_rect(self):
        """更新碰撞矩形"""
        self.collision_rect = pygame.Rect(
            self.rect.x + 4,
            self.rect.y + 4,
            self.rect.width - 8,
            self.rect.height - 8
        )
    
    def shoot(self, bullet_group, owner='player'):
        """
        射击
        
        参数:
            bullet_group: 子弹精灵组
            owner: 子弹所有者
        
        返回:
            Bullet: 新创建的子弹（如果成功射击）
            None: 如果射击冷却中
        """
        current_time = pygame.time.get_ticks()
        
        # 检查射击冷却
        if current_time - self.last_shot_time < self.fire_rate:
            return None
        
        # 更新射击时间
        self.last_shot_time = current_time
        
        # 计算子弹初始位置（炮口位置）
        bullet_x = self.rect.centerx
        bullet_y = self.rect.centery
        
        # 根据方向调整子弹位置
        if self.direction == 0:  # 上
            bullet_y = self.rect.top
        elif self.direction == 1:  # 右
            bullet_x = self.rect.right
        elif self.direction == 2:  # 下
            bullet_y = self.rect.bottom
        else:  # 左
            bullet_x = self.rect.left
        
        # 创建子弹
        bullet = Bullet(
            bullet_x, bullet_y,
            self.direction,
            self.bullet_speed,
            self.damage,
            owner
        )
        
        bullet_group.add(bullet)
        return bullet
    
    def take_damage(self, damage):
        """
        受到伤害
        
        参数:
            damage: 伤害值
        
        返回:
            bool: 是否死亡
        """
        # 无敌状态不受到伤害
        if self.invincible:
            return False
        
        self.health -= damage
        
        if self.health <= 0:
            self.kill()
            return True
        
        return False
    
    def set_invincible(self, duration=3000):
        """
        设置无敌状态
        
        参数:
            duration: 无敌持续时间（毫秒）
        """
        self.invincible = True
        self.invincible_time = pygame.time.get_ticks() + duration
    
    def update(self):
        """更新坦克状态"""
        # 更新无敌状态
        if self.invincible:
            if pygame.time.get_ticks() > self.invincible_time:
                self.invincible = False
    
    def draw(self, screen):
        """绘制坦克"""
        # 无敌状态下闪烁
        if self.invincible:
            # 每500毫秒闪烁一次
            if (pygame.time.get_ticks() // 200) % 2 == 0:
                screen.blit(self.image, self.rect)
        else:
            screen.blit(self.image, self.rect)
        
        # 绘制血条（如果受伤）
        if self.health < self.max_health:
            self._draw_health_bar(screen)
    
    def _draw_health_bar(self, screen):
        """
        绘制血条
        
        参数:
            screen: 屏幕表面
        """
        bar_width = self.rect.width
        bar_height = 4
        bar_x = self.rect.x
        bar_y = self.rect.y - 8
        
        # 背景
        pygame.draw.rect(screen, (0, 0, 0),
                        (bar_x, bar_y, bar_width, bar_height))
        
        # 血条
        health_ratio = self.health / self.max_health
        if health_ratio > 0.5:
            bar_color = (0, 255, 0)  # 绿色
        elif health_ratio > 0.25:
            bar_color = (255, 255, 0)  # 黄色
        else:
            bar_color = (255, 0, 0)  # 红色
        
        pygame.draw.rect(screen, bar_color,
                        (bar_x, bar_y, bar_width * health_ratio, bar_height))
