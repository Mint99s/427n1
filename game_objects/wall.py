# -*- coding: utf-8 -*-
"""
墙壁类
"""
import pygame
import os
from config import (
    WALLS_DIR, TILE_SIZE, WALL_TYPES
)


class Wall(pygame.sprite.Sprite):
    """墙壁基类"""
    
    def __init__(self, x, y, wall_type="brick"):
        """
        初始化墙壁
        
        参数:
            x: X坐标
            y: Y坐标
            wall_type: 墙壁类型 ('brick', 'steel', 'water', 'grass')
        """
        super().__init__()
        
        self.wall_type = wall_type
        self.type_info = WALL_TYPES.get(wall_type, WALL_TYPES["brick"])
        
        # 墙壁属性
        self.health = self.type_info["health"]
        self.destructible = self.type_info["destructible"]
        self.block_movement = self.type_info.get("block_movement", True)
        self.block_bullet = self.type_info.get("block_bullet", True)
        self.hiding = self.type_info.get("hiding", False)
        
        # 加载图像
        self._load_image()
        
        # 设置位置
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    
    def _load_image(self):
        """加载墙壁图像"""
        image_path = os.path.join(WALLS_DIR, f"wall_{self.wall_type}.png")
        
        if os.path.exists(image_path):
            self.image = pygame.image.load(image_path).convert_alpha()
        else:
            # 如果图像不存在，创建默认图像
            self.image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            color = self.type_info["color"]
            
            if self.wall_type == "brick":
                # 砖墙图案
                for row in range(4):
                    for col in range(2):
                        x = col * (TILE_SIZE // 2)
                        y = row * (TILE_SIZE // 4)
                        if row % 2 == 1:
                            x += TILE_SIZE // 4
                        pygame.draw.rect(self.image, color,
                                        (x, y, TILE_SIZE // 2, TILE_SIZE // 4))
                        pygame.draw.rect(self.image, (64, 64, 64),
                                        (x, y, TILE_SIZE // 2, TILE_SIZE // 4), 1)
            elif self.wall_type == "steel":
                # 钢墙
                pygame.draw.rect(self.image, color,
                                (0, 0, TILE_SIZE, TILE_SIZE))
                pygame.draw.line(self.image, (255, 255, 255), (5, 5), (TILE_SIZE - 5, 5), 2)
                pygame.draw.line(self.image, (128, 128, 128), 
                               (5, TILE_SIZE - 5), (TILE_SIZE - 5, TILE_SIZE - 5), 2)
            else:
                # 其他类型默认纯色
                pygame.draw.rect(self.image, color,
                                (0, 0, TILE_SIZE, TILE_SIZE))
    
    def take_damage(self, damage):
        """
        受到伤害
        
        参数:
            damage: 伤害值
        
        返回:
            True: 如果墙壁被摧毁
            False: 如果墙壁还存在
        """
        if not self.destructible:
            return False
        
        self.health -= damage
        if self.health <= 0:
            self.kill()
            return True
        return False
    
    def draw(self, screen):
        """绘制墙壁"""
        # 草丛不遮挡坦克，所以特殊处理
        if self.hiding:
            # 草丛可以在坦克上面显示
            screen.blit(self.image, self.rect)
        else:
            screen.blit(self.image, self.rect)


class Base(Wall):
    """基地类"""
    
    def __init__(self, x, y):
        """
        初始化基地
        
        参数:
            x, y: 基地位置
        """
        super().__init__(x, y, wall_type="base")
        
        # 重写基地属性
        self.health = 1
        self.destructible = True
        self.block_movement = True
        self.block_bullet = True
        self.hiding = False
        self.is_damaged = False
        
        # 加载基地图像
        self._load_base_images()
    
    def _load_base_images(self):
        """加载基地图像"""
        from config import UI_DIR
        
        # 完好的基地
        intact_path = os.path.join(UI_DIR, "base.png")
        # 被摧毁的基地
        damaged_path = os.path.join(UI_DIR, "base_damaged.png")
        
        if os.path.exists(intact_path):
            self.intact_image = pygame.image.load(intact_path).convert_alpha()
        else:
            # 创建默认基地图像
            self.intact_image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            # 绘制盾牌形状
            pygame.draw.polygon(self.intact_image, (255, 255, 0), [
                (TILE_SIZE // 2, 5),
                (TILE_SIZE - 5, TILE_SIZE // 3),
                (TILE_SIZE // 2, TILE_SIZE - 5),
                (5, TILE_SIZE // 3)
            ])
            pygame.draw.polygon(self.intact_image, (0, 0, 0), [
                (TILE_SIZE // 2, 5),
                (TILE_SIZE - 5, TILE_SIZE // 3),
                (TILE_SIZE // 2, TILE_SIZE - 5),
                (5, TILE_SIZE // 3)
            ], 2)
        
        if os.path.exists(damaged_path):
            self.damaged_image = pygame.image.load(damaged_path).convert_alpha()
        else:
            # 创建被摧毁的基地图像
            self.damaged_image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(self.damaged_image, (64, 64, 64),
                            (0, 0, TILE_SIZE, TILE_SIZE))
        
        # 当前显示的图像
        self.image = self.intact_image
    
    def take_damage(self, damage):
        """
        基地受到伤害
        
        参数:
            damage: 伤害值
        
        返回:
            True: 基地被摧毁（游戏结束）
            False: 基地还存在
        """
        self.health -= damage
        if self.health <= 0:
            self.is_damaged = True
            self.image = self.damaged_image
            return True
        return False
    
    def draw(self, screen):
        """绘制基地"""
        screen.blit(self.image, self.rect)
