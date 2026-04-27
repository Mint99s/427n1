# -*- coding: utf-8 -*-
"""
游戏素材生成器
生成坦克、子弹、墙壁等游戏所需的素材
"""
import pygame
import os
from config import (
    TANK_TYPES, ENEMY_TYPES, BOSS_TYPES, WALL_TYPES,
    TANKS_DIR, BULLETS_DIR, WALLS_DIR, UI_DIR, TILE_SIZE,
    GREEN, RED, YELLOW, BLACK, WHITE, GRAY, DARK_GRAY,
    BROWN, LIGHT_GRAY, BLUE, ORANGE, PURPLE, CYAN, PINK
)

class AssetGenerator:
    """素材生成器类"""
    
    def __init__(self):
        pygame.init()
        # 创建一个临时表面用于绘制
        self.surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    
    def draw_tank(self, color, direction=0, is_player=False, is_boss=False):
        """
        绘制坦克
        
        参数:
            color: 坦克主体颜色
            direction: 坦克朝向 (0=上, 1=右, 2=下, 3=左)
            is_player: 是否是玩家坦克
            is_boss: 是否是Boss
        """
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        
        # 坦克尺寸
        tank_width = TILE_SIZE - 8
        tank_height = TILE_SIZE - 8
        offset_x = (TILE_SIZE - tank_width) // 2
        offset_y = (TILE_SIZE - tank_height) // 2
        
        # 绘制履带
        track_width = 8
        track_height = tank_height
        pygame.draw.rect(surface, DARK_GRAY, 
                        (offset_x, offset_y, track_width, track_height))
        pygame.draw.rect(surface, DARK_GRAY, 
                        (offset_x + tank_width - track_width, offset_y, track_width, track_height))
        
        # 绘制履带纹理
        for i in range(4):
            pygame.draw.rect(surface, GRAY, 
                            (offset_x, offset_y + i * (track_height // 4), 
                             track_width, 2))
            pygame.draw.rect(surface, GRAY, 
                            (offset_x + tank_width - track_width, 
                             offset_y + i * (track_height // 4), track_width, 2))
        
        # 绘制坦克主体
        body_x = offset_x + track_width
        body_width = tank_width - track_width * 2
        pygame.draw.rect(surface, color, 
                        (body_x, offset_y + 4, body_width, tank_height - 8))
        
        # 绘制炮塔底座
        turret_radius = (body_width - 4) // 2
        turret_center_x = body_x + body_width // 2
        turret_center_y = offset_y + tank_height // 2
        pygame.draw.circle(surface, color, 
                          (turret_center_x, turret_center_y), turret_radius)
        pygame.draw.circle(surface, BLACK, 
                          (turret_center_x, turret_center_y), turret_radius, 2)
        
        # 绘制炮管（根据朝向）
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
        
        pygame.draw.rect(surface, DARK_GRAY, barrel_rect)
        pygame.draw.rect(surface, BLACK, barrel_rect, 1)
        
        # 如果是玩家坦克，添加标记
        if is_player:
            # 绘制玩家标识（白色星星）
            star_size = 6
            pygame.draw.polygon(surface, WHITE, [
                (turret_center_x, turret_center_y - star_size),
                (turret_center_x + star_size // 2, turret_center_y + star_size // 2),
                (turret_center_x - star_size // 2, turret_center_y + star_size // 2)
            ])
        
        # 如果是Boss，添加特殊标识
        if is_boss:
            # 绘制Boss标识（皇冠形状）
            crown_color = YELLOW
            crown_size = 8
            pygame.draw.polygon(surface, crown_color, [
                (turret_center_x, offset_y - 2),
                (turret_center_x + crown_size, offset_y + crown_size // 2),
                (turret_center_x - crown_size, offset_y + crown_size // 2)
            ])
        
        return surface
    
    def draw_bullet(self, direction=0, color=YELLOW, is_large=False):
        """
        绘制子弹
        
        参数:
            direction: 子弹方向
            color: 子弹颜色
            is_large: 是否是大型子弹（Boss）
        """
        size = 8 if not is_large else 12
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        
        # 绘制圆形子弹
        pygame.draw.circle(surface, color, (size // 2, size // 2), size // 2)
        pygame.draw.circle(surface, BLACK, (size // 2, size // 2), size // 2, 1)
        
        # 添加高光效果
        pygame.draw.circle(surface, WHITE, 
                          (size // 2 - 1, size // 2 - 1), size // 4)
        
        return surface
    
    def draw_wall(self, wall_type="brick"):
        """
        绘制墙壁
        
        参数:
            wall_type: 墙壁类型 (brick, steel, water, grass)
        """
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        
        if wall_type == "brick":
            # 砖墙
            brick_color = BROWN
            mortar_color = DARK_GRAY
            
            # 绘制砖块图案
            for row in range(4):
                for col in range(2):
                    x = col * (TILE_SIZE // 2)
                    y = row * (TILE_SIZE // 4)
                    
                    # 交错排列
                    if row % 2 == 1:
                        x += TILE_SIZE // 4
                    
                    pygame.draw.rect(surface, brick_color,
                                    (x, y, TILE_SIZE // 2, TILE_SIZE // 4))
                    pygame.draw.rect(surface, mortar_color,
                                    (x, y, TILE_SIZE // 2, TILE_SIZE // 4), 1)
                    
        elif wall_type == "steel":
            # 钢墙
            steel_color = LIGHT_GRAY
            pygame.draw.rect(surface, steel_color,
                            (0, 0, TILE_SIZE, TILE_SIZE))
            
            # 添加金属光泽
            pygame.draw.line(surface, WHITE, (5, 5), (TILE_SIZE - 5, 5), 2)
            pygame.draw.line(surface, GRAY, (5, TILE_SIZE - 5), 
                           (TILE_SIZE - 5, TILE_SIZE - 5), 2)
            
            # 添加铆钉效果
            for i in range(3):
                for j in range(3):
                    pygame.draw.circle(surface, GRAY,
                                      (10 + i * 12, 10 + j * 12), 2)
                    
        elif wall_type == "water":
            # 水域
            water_color = BLUE
            pygame.draw.rect(surface, water_color,
                            (0, 0, TILE_SIZE, TILE_SIZE))
            
            # 添加波纹效果
            for i in range(3):
                y = 10 + i * 12
                pygame.draw.arc(surface, CYAN,
                               (5, y, TILE_SIZE - 10, 10), 
                               0, 3.14, 2)
                    
        elif wall_type == "grass":
            # 草丛
            grass_color = GREEN
            pygame.draw.rect(surface, grass_color,
                            (0, 0, TILE_SIZE, TILE_SIZE))
            
            # 添加草丛纹理
            for i in range(8):
                x = 5 + i * 5
                height = 8 + (i % 3) * 4
                pygame.draw.line(surface, (34, 139, 34),  # 深绿色
                                (x, TILE_SIZE), 
                                (x, TILE_SIZE - height), 2)
        
        return surface
    
    def draw_base(self, is_damaged=False):
        """
        绘制基地
        
        参数:
            is_damaged: 是否被摧毁
        """
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        surface.fill((0, 0, 0, 0))
        
        if is_damaged:
            # 被摧毁的基地
            pygame.draw.rect(surface, DARK_GRAY,
                            (0, 0, TILE_SIZE, TILE_SIZE))
            # 添加火焰效果
            for i in range(3):
                x = 10 + i * 10
                height = 15 + (i % 2) * 5
                pygame.draw.polygon(surface, ORANGE, [
                    (x, TILE_SIZE - 5),
                    (x + 5, TILE_SIZE - 5 - height),
                    (x + 10, TILE_SIZE - 5)
                ])
        else:
            # 完好的基地
            # 绘制盾牌形状
            pygame.draw.polygon(surface, YELLOW, [
                (TILE_SIZE // 2, 5),
                (TILE_SIZE - 5, TILE_SIZE // 3),
                (TILE_SIZE // 2, TILE_SIZE - 5),
                (5, TILE_SIZE // 3)
            ])
            pygame.draw.polygon(surface, BLACK, [
                (TILE_SIZE // 2, 5),
                (TILE_SIZE - 5, TILE_SIZE // 3),
                (TILE_SIZE // 2, TILE_SIZE - 5),
                (5, TILE_SIZE // 3)
            ], 2)
            
            # 内部星星
            pygame.draw.polygon(surface, RED, [
                (TILE_SIZE // 2, TILE_SIZE // 2 - 6),
                (TILE_SIZE // 2 + 4, TILE_SIZE // 2 + 2),
                (TILE_SIZE // 2 - 4, TILE_SIZE // 2 + 2)
            ])
        
        return surface
    
    def generate_all_assets(self):
        """生成所有游戏素材"""
        print("正在生成游戏素材...")
        
        # 生成玩家坦克（所有类型，4个方向）
        print("生成玩家坦克素材...")
        for tank_type, tank_info in TANK_TYPES.items():
            for direction in range(4):
                tank_surface = self.draw_tank(
                    tank_info["color"], direction, is_player=True
                )
                filename = f"player_{tank_type}_{direction}.png"
                filepath = os.path.join(TANKS_DIR, filename)
                pygame.image.save(tank_surface, filepath)
                print(f"  已创建: {filename}")
        
        # 生成敌人坦克
        print("生成敌人坦克素材...")
        for enemy_type, enemy_info in ENEMY_TYPES.items():
            for direction in range(4):
                tank_surface = self.draw_tank(
                    enemy_info["color"], direction, is_player=False
                )
                filename = f"enemy_{enemy_type}_{direction}.png"
                filepath = os.path.join(TANKS_DIR, filename)
                pygame.image.save(tank_surface, filepath)
                print(f"  已创建: {filename}")
        
        # 生成Boss坦克
        print("生成Boss坦克素材...")
        for boss_type, boss_info in BOSS_TYPES.items():
            for direction in range(4):
                tank_surface = self.draw_tank(
                    boss_info["color"], direction, is_player=False, is_boss=True
                )
                filename = f"boss_{boss_type}_{direction}.png"
                filepath = os.path.join(TANKS_DIR, filename)
                pygame.image.save(tank_surface, filepath)
                print(f"  已创建: {filename}")
        
        # 生成子弹
        print("生成子弹素材...")
        # 普通子弹
        bullet_surface = self.draw_bullet(color=YELLOW, is_large=False)
        pygame.image.save(bullet_surface, os.path.join(BULLETS_DIR, "bullet.png"))
        
        # 大型子弹（Boss）
        large_bullet_surface = self.draw_bullet(color=RED, is_large=True)
        pygame.image.save(large_bullet_surface, os.path.join(BULLETS_DIR, "bullet_boss.png"))
        
        # 敌人子弹
        enemy_bullet_surface = self.draw_bullet(color=PINK, is_large=False)
        pygame.image.save(enemy_bullet_surface, os.path.join(BULLETS_DIR, "bullet_enemy.png"))
        print("  已创建子弹素材")
        
        # 生成墙壁
        print("生成墙壁素材...")
        for wall_type in WALL_TYPES.keys():
            wall_surface = self.draw_wall(wall_type)
            filename = f"wall_{wall_type}.png"
            filepath = os.path.join(WALLS_DIR, filename)
            pygame.image.save(wall_surface, filepath)
            print(f"  已创建: {filename}")
        
        # 生成基地
        print("生成基地素材...")
        base_surface = self.draw_base(is_damaged=False)
        pygame.image.save(base_surface, os.path.join(UI_DIR, "base.png"))
        
        base_damaged_surface = self.draw_base(is_damaged=True)
        pygame.image.save(base_damaged_surface, os.path.join(UI_DIR, "base_damaged.png"))
        print("  已创建基地素材")
        
        print("\n所有素材生成完成！")
        print(f"素材目录: {os.path.dirname(TANKS_DIR)}")


def generate_map_files():
    """生成关卡地图文件"""
    print("\n生成关卡地图文件...")
    
    # 地图符号说明:
    # 0 = 空地
    # 1 = 砖墙 (可破坏)
    # 2 = 钢墙 (不可破坏)
    # 3 = 水域 (坦克不能通过)
    # 4 = 草丛 (可以隐藏)
    # B = 基地位置
    # P = 玩家出生点
    # E = 敌人出生点
    
    # 第一关地图
    level1_map = [
        "00000000000000000000",
        "0E00000000000000000E",
        "00000000000000000000",
        "00110022000022001100",
        "00110022000022001100",
        "00000000000000000000",
        "00001100000000110000",
        "00001100000000110000",
        "00000000444400000000",
        "00000000444400000000",
        "00220000000000002200",
        "00220000000000002200",
        "00000000000000000000",
        "01100000000000000110",
        "01100000000000000110",
    ]
    
    # 第二关地图
    level2_map = [
        "00000000000000000000",
        "0E00000000000000000E",
        "00002222000022220000",
        "00002222000022220000",
        "00000000000000000000",
        "11000044444444000011",
        "11000044444444000011",
        "00000000000000000000",
        "00110000333300001100",
        "00110000333300001100",
        "00000000000000000000",
        "00002200000000220000",
        "00002200000000220000",
        "00000000000000000000",
        "01100000000000000110",
    ]
    
    # 第三关地图
    level3_map = [
        "00000000000000000000",
        "0E00000000000000000E",
        "00222000000000022200",
        "00222000000000022200",
        "00000000444400000000",
        "11000000444400000011",
        "11000000000000000011",
        "00003300000000330000",
        "00003300111100330000",
        "00000000111100000000",
        "00220000000000002200",
        "00220000000000002200",
        "00000000444400000000",
        "00000000444400000000",
        "01100000000000000110",
    ]
    
    # 保存地图文件
    from config import MAPS_DIR
    
    maps = [
        ("level1.txt", level1_map),
        ("level2.txt", level2_map),
        ("level3.txt", level3_map)
    ]
    
    for filename, map_data in maps:
        filepath = os.path.join(MAPS_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            for line in map_data:
                f.write(line + '\n')
        print(f"  已创建: {filename}")
    
    print("\n地图文件生成完成！")


if __name__ == "__main__":
    # 生成素材
    generator = AssetGenerator()
    generator.generate_all_assets()
    
    # 生成地图文件
    generate_map_files()
