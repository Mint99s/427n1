# -*- coding: utf-8 -*-
"""
子弹类
"""
import pygame
import os
from config import (
    BULLETS_DIR, SCREEN_WIDTH, SCREEN_HEIGHT,
    YELLOW, RED, PINK
)


class Bullet(pygame.sprite.Sprite):
    """子弹基类"""
    
    def __init__(self, x, y, direction, speed, damage, owner, is_large=False):
        """
        初始化子弹
        
        参数:
            x: 初始X坐标
            y: 初始Y坐标
            direction: 方向 (0=上, 1=右, 2=下, 3=左)
            speed: 子弹速度
            damage: 子弹伤害
            owner: 子弹所有者 ('player', 'enemy', 'boss')
            is_large: 是否是大型子弹
        """
        super().__init__()
        
        self.direction = direction
        self.speed = speed
        self.damage = damage
        self.owner = owner
        self.is_large = is_large
        
        # 加载子弹图像
        self._load_image()
        
        # 设置初始位置
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        # 根据方向设置速度分量
        self._set_velocity()
    
    def _load_image(self):
        """加载子弹图像"""
        if self.is_large:
            # Boss大型子弹
            image_path = os.path.join(BULLETS_DIR, "bullet_boss.png")
        elif self.owner == 'enemy':
            # 敌人子弹
            image_path = os.path.join(BULLETS_DIR, "bullet_enemy.png")
        else:
            # 玩家子弹
            image_path = os.path.join(BULLETS_DIR, "bullet.png")
        
        if os.path.exists(image_path):
            self.image = pygame.image.load(image_path).convert_alpha()
        else:
            # 如果图像不存在，创建默认子弹
            size = 12 if self.is_large else 8
            self.image = pygame.Surface((size, size), pygame.SRCALPHA)
            if self.owner == 'enemy':
                color = PINK
            elif self.is_large:
                color = RED
            else:
                color = YELLOW
            pygame.draw.circle(self.image, color, (size // 2, size // 2), size // 2)
            pygame.draw.circle(self.image, (0, 0, 0), (size // 2, size // 2), size // 2, 1)
    
    def _set_velocity(self):
        """根据方向设置速度分量"""
        if self.direction == 0:  # 上
            self.velocity_x = 0
            self.velocity_y = -self.speed
        elif self.direction == 1:  # 右
            self.velocity_x = self.speed
            self.velocity_y = 0
        elif self.direction == 2:  # 下
            self.velocity_x = 0
            self.velocity_y = self.speed
        else:  # 左
            self.velocity_x = -self.speed
            self.velocity_y = 0
    
    def update(self):
        """更新子弹位置"""
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # 检查是否超出屏幕边界
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()
    
    def draw(self, screen):
        """绘制子弹"""
        screen.blit(self.image, self.rect)


class TrackingBullet(Bullet):
    """追踪子弹（Boss特殊能力）"""
    
    def __init__(self, x, y, direction, speed, damage, owner, target=None):
        """
        初始化追踪子弹
        
        参数:
            target: 追踪目标（通常是玩家）
        """
        super().__init__(x, y, direction, speed, damage, owner, is_large=False)
        self.target = target
        self.turn_speed = 0.05  # 转向速度
    
    def update(self):
        """更新追踪子弹位置"""
        if self.target and self.target.alive():
            # 计算朝向目标的方向
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            
            # 计算目标方向的单位向量
            distance = (dx ** 2 + dy ** 2) ** 0.5
            if distance > 0:
                target_vx = (dx / distance) * self.speed
                target_vy = (dy / distance) * self.speed
                
                # 平滑转向
                self.velocity_x += (target_vx - self.velocity_x) * self.turn_speed
                self.velocity_y += (target_vy - self.velocity_y) * self.turn_speed
        
        # 更新位置
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # 检查是否超出屏幕边界
        if (self.rect.right < 0 or self.rect.left > SCREEN_WIDTH or
            self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT):
            self.kill()


class MultiBullet:
    """多重射击管理器"""
    
    @staticmethod
    def create_multiple_bullets(x, y, direction, speed, damage, owner, count=3, spread=15):
        """
        创建多个子弹（扇形发射）
        
        参数:
            x, y: 发射位置
            direction: 主方向
            speed: 子弹速度
            damage: 子弹伤害
            owner: 子弹所有者
            count: 子弹数量
            spread: 扩散角度（度）
        
        返回:
            bullets: 子弹列表
        """
        bullets = []
        
        # 基础方向向量
        if direction == 0:  # 上
            base_vx, base_vy = 0, -speed
        elif direction == 1:  # 右
            base_vx, base_vy = speed, 0
        elif direction == 2:  # 下
            base_vx, base_vy = 0, speed
        else:  # 左
            base_vx, base_vy = -speed, 0
        
        # 计算每个子弹的偏移
        half_count = count // 2
        angle_spread = spread / max(count - 1, 1)
        
        for i in range(count):
            # 计算偏移角度
            offset_angle = (i - half_count) * angle_spread
            
            # 创建子弹
            bullet = Bullet(x, y, direction, speed, damage, owner)
            
            # 调整速度向量（简化版：只在垂直于主方向上偏移）
            if direction in [0, 2]:  # 上下方向，水平偏移
                bullet.velocity_x = (offset_angle / 90) * speed * 0.5
                bullet.velocity_y = base_vy
            else:  # 左右方向，垂直偏移
                bullet.velocity_x = base_vx
                bullet.velocity_y = (offset_angle / 90) * speed * 0.5
            
            bullets.append(bullet)
        
        return bullets
