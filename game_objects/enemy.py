# -*- coding: utf-8 -*-
"""
敌人坦克类
包含AI行为
"""
import pygame
import random
import time
from config import (
    ENEMY_TYPES, SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE
)
from game_objects.tank import Tank
from game_objects.bullet import MultiBullet, TrackingBullet


class Enemy(Tank):
    """敌人坦克基类"""
    
    def __init__(self, x, y, enemy_type="normal"):
        """
        初始化敌人坦克
        
        参数:
            x, y: 初始位置
            enemy_type: 敌人类型
        """
        super().__init__(x, y, enemy_type, is_player=False)
        
        self.enemy_type = enemy_type
        self.ai_type = self.tank_info.get("ai_type", "random")
        
        # AI行为参数
        self.direction_change_timer = 0
        self.direction_change_interval = 60 + random.randint(0, 60)  # 帧
        self.shoot_chance = 0.02  # 每帧射击概率
        self.move_counter = 0
        self.max_move_distance = random.randint(2, 5) * TILE_SIZE
        
        # 初始方向朝下
        self.set_direction(2)
    
    def update_ai(self, player, walls, enemy_group, bullet_group):
        """
        更新AI行为
        
        参数:
            player: 玩家坦克（用于追踪）
            walls: 墙壁精灵组
            enemy_group: 敌人精灵组
            bullet_group: 子弹精灵组
        """
        if self.ai_type == "track" and player and player.alive():
            self._update_tracking_ai(player, walls, enemy_group, bullet_group)
        else:
            self._update_random_ai(walls, enemy_group, bullet_group)
    
    def _update_random_ai(self, walls, enemy_group, bullet_group):
        """
        随机移动AI
        
        参数:
            walls: 墙壁精灵组
            enemy_group: 敌人精灵组
            bullet_group: 子弹精灵组
        """
        # 增加计时器
        self.direction_change_timer += 1
        self.move_counter += 1
        
        # 尝试移动当前方向
        other_tanks = [t for t in enemy_group if t != self]
        moved = self.move(self.direction, walls, other_tanks)
        
        # 如果不能移动或者移动时间过长，改变方向
        if not moved or self.direction_change_timer >= self.direction_change_interval:
            # 随机选择新方向
            possible_directions = [0, 1, 2, 3]
            # 避免继续朝当前方向（除非没有其他选择）
            if len(possible_directions) > 1 and self.direction in possible_directions:
                possible_directions.remove(self.direction)
            
            new_direction = random.choice(possible_directions)
            self.set_direction(new_direction)
            
            # 重置计时器
            self.direction_change_timer = 0
            self.direction_change_interval = 60 + random.randint(0, 60)
            
            # 尝试新方向
            self.move(self.direction, walls, other_tanks)
        
        # 随机射击
        if random.random() < self.shoot_chance:
            self.shoot(bullet_group, owner='enemy')
    
    def _update_tracking_ai(self, player, walls, enemy_group, bullet_group):
        """
        追踪玩家AI
        
        参数:
            player: 玩家坦克
            walls: 墙壁精灵组
            enemy_group: 敌人精灵组
            bullet_group: 子弹精灵组
        """
        self.direction_change_timer += 1
        
        # 计算与玩家的距离
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        
        # 决定朝向哪个方向
        if abs(dx) > abs(dy):
            # 水平方向更近
            if dx > 0:
                target_direction = 1  # 右
            else:
                target_direction = 3  # 左
        else:
            # 垂直方向更近
            if dy > 0:
                target_direction = 2  # 下
            else:
                target_direction = 0  # 上
        
        # 尝试朝目标方向移动
        other_tanks = [t for t in enemy_group if t != self]
        moved = self.move(target_direction, walls, other_tanks)
        
        # 如果不能移动，尝试其他方向
        if not moved:
            # 尝试朝玩家的另一个轴方向移动
            if target_direction in [0, 2]:  # 上下方向受阻，尝试左右
                if dx > 0:
                    alt_direction = 1
                else:
                    alt_direction = 3
            else:  # 左右方向受阻，尝试上下
                if dy > 0:
                    alt_direction = 2
                else:
                    alt_direction = 0
            
            self.move(alt_direction, walls, other_tanks)
        
        # 如果朝向玩家，尝试射击
        if self.direction == target_direction:
            # 检查是否在同一行或同一列（简化版）
            is_same_row = abs(self.rect.centery - player.rect.centery) < TILE_SIZE
            is_same_col = abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE
            
            if (is_same_row and target_direction in [1, 3]) or \
               (is_same_col and target_direction in [0, 2]):
                if random.random() < self.shoot_chance * 2:  # 追踪敌人射击更频繁
                    self.shoot(bullet_group, owner='enemy')
        else:
            # 随机射击
            if random.random() < self.shoot_chance:
                self.shoot(bullet_group, owner='enemy')


class Boss(Tank):
    """Boss坦克类"""
    
    def __init__(self, x, y, boss_type="level1"):
        """
        初始化Boss坦克
        
        参数:
            x, y: 初始位置
            boss_type: Boss类型
        """
        from config import BOSS_TYPES
        
        self.is_boss = True
        self.boss_type = boss_type
        self.boss_info = BOSS_TYPES.get(boss_type, BOSS_TYPES["level1"])
        
        # 调用父类初始化
        super().__init__(x, y, boss_type, is_player=False, tank_info=self.boss_info)
        
        # Boss特殊属性
        self.ai_type = self.boss_info.get("ai_type", "boss")
        self.special_ability = self.boss_info.get("special_ability", "")
        
        # 行为模式
        self.behavior_mode = "patrol"  # patrol, aggressive, retreat
        self.behavior_timer = 0
        self.behavior_interval = 120  # 帧
        
        # 特殊技能冷却
        self.special_ability_cooldown = 0
        self.special_ability_interval = 180  # 帧
        
        # 阶段标记（根据血量改变行为）
        self.phase = 1
        self.phase_2_threshold = self.max_health * 0.6
        self.phase_3_threshold = self.max_health * 0.3
        
        # 移动参数
        self.target_direction = 2  # 初始朝下
        self.move_timer = 0
        self.move_interval = 30  # 帧
    
    def update_ai(self, player, walls, enemy_group, bullet_group):
        """
        更新Boss AI
        
        参数:
            player: 玩家坦克
            walls: 墙壁精灵组
            enemy_group: 敌人精灵组
            bullet_group: 子弹精灵组
        """
        # 更新阶段
        self._update_phase()
        
        # 更新计时器
        self.behavior_timer += 1
        self.special_ability_cooldown += 1
        self.move_timer += 1
        
        # 根据阶段调整行为
        if self.phase == 1:
            self._phase_1_behavior(player, walls, enemy_group, bullet_group)
        elif self.phase == 2:
            self._phase_2_behavior(player, walls, enemy_group, bullet_group)
        else:
            self._phase_3_behavior(player, walls, enemy_group, bullet_group)
    
    def _update_phase(self):
        """根据血量更新阶段"""
        if self.health <= self.phase_3_threshold:
            if self.phase != 3:
                self.phase = 3
                # 第三阶段：提升属性
                self.fire_rate = int(self.fire_rate * 0.7)
                self.bullet_speed = int(self.bullet_speed * 1.3)
        elif self.health <= self.phase_2_threshold:
            if self.phase != 2:
                self.phase = 2
                # 第二阶段：提升属性
                self.fire_rate = int(self.fire_rate * 0.8)
                self.bullet_speed = int(self.bullet_speed * 1.2)
    
    def _phase_1_behavior(self, player, walls, enemy_group, bullet_group):
        """第一阶段：巡逻模式"""
        # 定时改变方向
        if self.move_timer >= self.move_interval:
            self.move_timer = 0
            # 随机选择方向（避开边界）
            possible_directions = []
            if self.rect.top > 100:
                possible_directions.append(0)  # 上
            if self.rect.bottom < SCREEN_HEIGHT - 100:
                possible_directions.append(2)  # 下
            if self.rect.left > 50:
                possible_directions.append(3)  # 左
            if self.rect.right < SCREEN_WIDTH - 50:
                possible_directions.append(1)  # 右
            
            if possible_directions:
                self.target_direction = random.choice(possible_directions)
        
        # 移动
        other_tanks = [t for t in enemy_group if t != self]
        moved = self.move(self.target_direction, walls, other_tanks)
        
        if not moved:
            # 改变方向
            self.target_direction = random.choice([0, 1, 2, 3])
        
        # 定时射击
        if self.behavior_timer % 30 == 0:  # 每30帧尝试射击
            self.shoot(bullet_group, owner='enemy')
        
        # 特殊技能
        if self.special_ability_cooldown >= self.special_ability_interval:
            self._use_special_ability(player, bullet_group)
            self.special_ability_cooldown = 0
    
    def _phase_2_behavior(self, player, walls, enemy_group, bullet_group):
        """第二阶段：激进模式"""
        if player and player.alive():
            # 追踪玩家
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            
            if abs(dx) > abs(dy):
                if dx > 0:
                    target_dir = 1
                else:
                    target_dir = 3
            else:
                if dy > 0:
                    target_dir = 2
                else:
                    target_dir = 0
            
            other_tanks = [t for t in enemy_group if t != self]
            moved = self.move(target_dir, walls, other_tanks)
            
            if not moved:
                # 尝试其他方向
                self.move(random.choice([0, 1, 2, 3]), walls, other_tanks)
        
        # 更频繁射击
        if self.behavior_timer % 20 == 0:
            self.shoot(bullet_group, owner='enemy')
        
        # 特殊技能冷却更短
        if self.special_ability_cooldown >= self.special_ability_interval * 0.7:
            self._use_special_ability(player, bullet_group)
            self.special_ability_cooldown = 0
    
    def _phase_3_behavior(self, player, walls, enemy_group, bullet_group):
        """第三阶段：狂暴模式"""
        # 快速移动
        if self.move_timer >= self.move_interval // 2:
            self.move_timer = 0
            self.target_direction = random.choice([0, 1, 2, 3])
        
        other_tanks = [t for t in enemy_group if t != self]
        self.move(self.target_direction, walls, other_tanks)
        
        # 疯狂射击
        if self.behavior_timer % 10 == 0:
            self.shoot(bullet_group, owner='enemy')
        
        # 频繁使用特殊技能
        if self.special_ability_cooldown >= self.special_ability_interval * 0.5:
            self._use_special_ability(player, bullet_group)
            self.special_ability_cooldown = 0
    
    def _use_special_ability(self, player, bullet_group):
        """
        使用特殊技能
        
        参数:
            player: 玩家坦克
            bullet_group: 子弹精灵组
        """
        if self.special_ability == "快速射击":
            # 快速连续射击3次
            for i in range(3):
                bullet = self.shoot(bullet_group, owner='enemy')
                if bullet:
                    bullet.damage = self.damage
                    
        elif self.special_ability == "多重射击":
            # 扇形发射多枚子弹
            bullets = MultiBullet.create_multiple_bullets(
                self.rect.centerx,
                self.rect.centery,
                self.direction,
                self.bullet_speed,
                self.damage,
                'enemy',
                count=5,
                spread=30
            )
            for bullet in bullets:
                bullet_group.add(bullet)
                
        elif self.special_ability == "追踪导弹":
            # 发射追踪子弹
            if player and player.alive():
                # 朝玩家大概方向发射
                dx = player.rect.centerx - self.rect.centerx
                dy = player.rect.centery - self.rect.centery
                
                if abs(dx) > abs(dy):
                    direction = 1 if dx > 0 else 3
                else:
                    direction = 2 if dy > 0 else 0
                
                tracking_bullet = TrackingBullet(
                    self.rect.centerx,
                    self.rect.centery,
                    direction,
                    self.bullet_speed * 0.8,
                    self.damage,
                    'enemy',
                    target=player
                )
                bullet_group.add(tracking_bullet)
    
    def draw(self, screen):
        """绘制Boss（带Boss血条）"""
        super().draw(screen)
        
        # 绘制Boss名称和阶段指示
        font = pygame.font.Font(None, 20)
        name_text = font.render(f"{self.boss_info['name']} (Phase {self.phase})", True, (255, 0, 0))
        screen.blit(name_text, (self.rect.x, self.rect.y - 25))
        
        # 绘制大型血条
        bar_width = self.rect.width * 1.5
        bar_height = 6
        bar_x = self.rect.centerx - bar_width // 2
        bar_y = self.rect.y - 15
        
        # 背景
        pygame.draw.rect(screen, (0, 0, 0),
                        (bar_x, bar_y, bar_width, bar_height))
        
        # 血条
        health_ratio = self.health / self.max_health
        if health_ratio > 0.6:
            bar_color = (0, 255, 0)
        elif health_ratio > 0.3:
            bar_color = (255, 255, 0)
        else:
            bar_color = (255, 0, 0)
        
        pygame.draw.rect(screen, bar_color,
                        (bar_x, bar_y, bar_width * health_ratio, bar_height))
        pygame.draw.rect(screen, (255, 255, 255),
                        (bar_x, bar_y, bar_width, bar_height), 1)
