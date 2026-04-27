# -*- coding: utf-8 -*-
"""
游戏主循环
负责游戏逻辑、碰撞检测、渲染等核心功能
"""
import pygame
import random
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, FPS,
    WHITE, BLACK, GRAY, DARK_GRAY, GREEN, YELLOW, RED,
    FONT_SIZE_TITLE, FONT_SIZE_SUBTITLE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
    PLAYER_INITIAL_LIVES,
    STATE_MENU, STATE_LEVEL_SELECT, STATE_TANK_SELECT,
    STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER, STATE_VICTORY
)
from game_objects.tank import Tank
from game_objects.bullet import Bullet
from game_objects.wall import Wall, Base
from levels.level_manager import LevelManager
from ui.main_menu import MainMenu
from ui.level_select import LevelSelect
from ui.tank_select import TankSelect


class Game:
    """游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        pygame.init()
        pygame.mixer.init()
        
        # 设置显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("坦克大战")
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.state = STATE_MENU
        self.previous_state = None
        
        # 加载字体
        self._load_fonts()
        
        # 初始化UI界面
        self.main_menu = MainMenu(self.screen)
        self.level_manager = LevelManager()
        self.level_select = LevelSelect(self.screen, self.level_manager)
        self.tank_select = TankSelect(self.screen)
        
        # 游戏对象
        self.player = None
        self.player_lives = PLAYER_INITIAL_LIVES
        self.player_tank_type = "basic"
        self.selected_level = None
        
        # 游戏对象组
        self.player_group = pygame.sprite.GroupSingle()  # 玩家精灵组（用于alive()检查）
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        
        # 敌人生成计时器
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 120  # 帧（约2秒）
        
        # 暂停状态
        self.paused = False
        
        # 游戏结束/胜利延迟
        self.transition_timer = 0
        self.transition_delay = 180  # 帧（约3秒）
    
    def _load_fonts(self):
        """加载字体"""
        try:
            font_names = ['simhei', 'microsoftyahei', 'msyh', 'simkai', 'simsun']
            self.title_font = None
            self.subtitle_font = None
            self.normal_font = None
            self.small_font = None
            
            for font_name in font_names:
                try:
                    self.title_font = pygame.font.SysFont(font_name, FONT_SIZE_TITLE, bold=True)
                    self.subtitle_font = pygame.font.SysFont(font_name, FONT_SIZE_SUBTITLE)
                    self.normal_font = pygame.font.SysFont(font_name, FONT_SIZE_NORMAL)
                    self.small_font = pygame.font.SysFont(font_name, FONT_SIZE_SMALL)
                    break
                except:
                    continue
            
            if self.title_font is None:
                self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
                self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
                self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
                self.small_font = pygame.font.Font(None, FONT_SIZE_SMALL)
                
        except Exception as e:
            self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
            self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
            self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
            self.small_font = pygame.font.Font(None, FONT_SIZE_SMALL)
    
    def start_game(self):
        """开始游戏"""
        # 加载选中的关卡
        if self.selected_level:
            self.level_manager.load_level(self.selected_level)
        
        # 重置游戏状态
        self.player_lives = PLAYER_INITIAL_LIVES
        self.bullets.empty()
        self.enemy_bullets.empty()
        self.enemy_spawn_timer = 0
        self.transition_timer = 0
        
        # 创建玩家
        self._spawn_player()
    
    def _spawn_player(self):
        """生成玩家坦克"""
        # 清空之前的玩家
        self.player_group.empty()
        
        if hasattr(self.level_manager, 'player_spawn'):
            x, y = self.level_manager.player_spawn
        else:
            x = SCREEN_WIDTH // 2 - TILE_SIZE
            y = SCREEN_HEIGHT - TILE_SIZE * 2
        
        self.player = Tank(x, y, self.player_tank_type, is_player=True)
        self.player.set_invincible(3000)  # 3秒无敌
        
        # 将玩家添加到精灵组（使alive()能正常工作
        self.player_group.add(self.player)
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            # 根据游戏状态处理事件
            if self.state == STATE_MENU:
                self.main_menu.handle_event(event)
            elif self.state == STATE_LEVEL_SELECT:
                self.level_select.handle_event(event)
            elif self.state == STATE_TANK_SELECT:
                self.tank_select.handle_event(event)
            elif self.state == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self._toggle_pause()
            elif self.state == STATE_PAUSED:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                        self._toggle_pause()
                    elif event.key == pygame.K_q:
                        self.state = STATE_MENU
        
        return True
    
    def _toggle_pause(self):
        """切换暂停状态"""
        self.paused = not self.paused
        if self.paused:
            self.previous_state = self.state
            self.state = STATE_PAUSED
        else:
            self.state = self.previous_state
    
    def update(self):
        """更新游戏逻辑"""
        if self.state == STATE_MENU:
            self.main_menu.update()
            next_state = self.main_menu.get_next_state()
            if next_state:
                self.state = next_state
        
        elif self.state == STATE_LEVEL_SELECT:
            self.level_select.update()
            next_state = self.level_select.get_next_state()
            if next_state:
                self.selected_level = self.level_select.get_selected_level()
                self.state = next_state
        
        elif self.state == STATE_TANK_SELECT:
            self.tank_select.update()
            next_state = self.tank_select.get_next_state()
            if next_state:
                self.player_tank_type = self.tank_select.get_selected_tank()
                self.start_game()
                self.state = next_state
        
        elif self.state == STATE_PLAYING:
            self._update_gameplay()
        
        elif self.state == STATE_PAUSED:
            # 暂停状态不更新游戏逻辑
            pass
        
        elif self.state == STATE_GAME_OVER or self.state == STATE_VICTORY:
            self.transition_timer += 1
            if self.transition_timer >= self.transition_delay:
                # 自动返回主菜单
                self.state = STATE_MENU
    
    def _update_gameplay(self):
        """更新游戏玩法逻辑"""
        # 更新玩家
        if self.player and self.player.alive():
            self._handle_player_input()
            self.player.update()
        
        # 更新敌人AI
        for enemy in self.level_manager.enemies:
            if hasattr(enemy, 'update_ai'):
                enemy.update_ai(
                    self.player,
                    self.level_manager.walls,
                    self.level_manager.enemies,
                    self.enemy_bullets
                )
            enemy.update()
        
        # 生成敌人
        self._spawn_enemies()
        
        # 检查是否应该生成Boss
        self._check_boss_spawn()
        
        # 更新子弹
        self.bullets.update()
        self.enemy_bullets.update()
        
        # 碰撞检测
        self._check_collisions()
        
        # 检查游戏结束条件
        self._check_game_conditions()
    
    def _handle_player_input(self):
        """处理玩家输入"""
        keys = pygame.key.get_pressed()
        
        # 移动
        other_tanks = list(self.level_manager.enemies)
        
        # 收集所有按下的方向键（按优先级）
        # 优先级：上 > 下 > 左 > 右（或者让最新的按键生效）
        # 这里我们使用：检查所有方向键，让玩家可以转向即使不能移动
        
        # 注意：我们不使用 elif，而是检查所有方向键
        # 但坦克一次只能朝一个方向移动，所以我们需要决定哪个方向优先
        
        # 方案：如果只有一个方向键被按下，使用它
        # 如果有多个方向键被按下，按上->右->下->左的优先级选择
        
        pressed_directions = []
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            pressed_directions.append(0)  # 上
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            pressed_directions.append(1)  # 右
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            pressed_directions.append(2)  # 下
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            pressed_directions.append(3)  # 左
        
        # 如果有方向键被按下
        if pressed_directions:
            # 选择第一个按下的方向（按优先级）
            # 或者：如果当前方向在按下的方向中，继续朝当前方向
            # 这样玩家可以在保持移动的同时尝试其他方向
            
            # 更好的方案：
            # 1. 如果玩家当前方向在按下的方向中，继续朝当前方向
            # 2. 否则，选择第一个按下的方向
            
            if self.player.direction in pressed_directions:
                # 继续朝当前方向
                self.player.move(self.player.direction, self.level_manager.walls, other_tanks)
            else:
                # 选择第一个按下的方向（转向新方向）
                direction = pressed_directions[0]
                self.player.move(direction, self.level_manager.walls, other_tanks)
        
        # 射击 - 使用独立的按键检测
        # 注意：这里使用 pygame.key.get_pressed() 意味着按住射击键会持续射击
        # 这是坦克大战的经典行为（受冷却时间限制）
        if keys[pygame.K_SPACE] or keys[pygame.K_j]:
            self.player.shoot(self.bullets, owner='player')
    
    def _spawn_enemies(self):
        """生成敌人"""
        # 只有在普通敌人还有剩余时才生成
        if self.level_manager.enemies_remaining > 0 and not self.level_manager.boss_spawned:
            self.enemy_spawn_timer += 1
            
            # 限制屏幕上敌人数量
            max_enemies_on_screen = 4
            current_enemies = len([e for e in self.level_manager.enemies 
                                   if not hasattr(e, 'is_boss')])
            
            if (self.enemy_spawn_timer >= self.enemy_spawn_interval and 
                current_enemies < max_enemies_on_screen):
                self.level_manager.spawn_enemy()
                self.enemy_spawn_timer = 0
    
    def _check_boss_spawn(self):
        """检查是否应该生成Boss"""
        # 当所有普通敌人都已生成且场上敌人很少时生成Boss
        if (self.level_manager.enemies_remaining <= 0 and 
            not self.level_manager.boss_spawned and
            len(self.level_manager.enemies) <= 1):
            self.level_manager.spawn_boss()
    
    def _check_collisions(self):
        """检查碰撞"""
        # 玩家子弹击中敌人
        for bullet in self.bullets:
            # 击中敌人
            enemies_hit = pygame.sprite.spritecollide(
                bullet, self.level_manager.enemies, False
            )
            for enemy in enemies_hit:
                if enemy.take_damage(bullet.damage):
                    # 敌人死亡
                    pass
                bullet.kill()
                break
            
            # 击中墙壁
            for wall in self.level_manager.walls:
                if bullet.rect.colliderect(wall.rect):
                    # 检查墙壁是否阻挡子弹
                    if hasattr(wall, 'block_bullet') and not wall.block_bullet:
                        continue  # 草丛等不阻挡子弹
                    
                    # 可破坏墙壁
                    if hasattr(wall, 'destructible') and wall.destructible:
                        wall.take_damage(bullet.damage)
                    
                    bullet.kill()
                    break
        
        # 敌人子弹击中玩家
        if self.player and self.player.alive():
            bullets_hit = pygame.sprite.spritecollide(
                self.player, self.enemy_bullets, True
            )
            for bullet in bullets_hit:
                if self.player.take_damage(bullet.damage):
                    # 玩家死亡
                    self.player_lives -= 1
                    if self.player_lives > 0:
                        # 还有生命，重新生成
                        self._spawn_player()
        
        # 敌人子弹击中其他敌人（不处理，避免友军伤害）
        
        # 敌人子弹击中墙壁
        for bullet in self.enemy_bullets:
            for wall in self.level_manager.walls:
                if bullet.rect.colliderect(wall.rect):
                    if hasattr(wall, 'block_bullet') and not wall.block_bullet:
                        continue
                    
                    if hasattr(wall, 'destructible') and wall.destructible:
                        wall.take_damage(bullet.damage)
                    
                    bullet.kill()
                    break
    
    def _check_game_conditions(self):
        """检查游戏结束条件"""
        # 基地被摧毁
        if self.level_manager.base and self.level_manager.base.is_damaged:
            self.state = STATE_GAME_OVER
        
        # 玩家生命耗尽
        if self.player_lives <= 0 and (not self.player or not self.player.alive()):
            self.state = STATE_GAME_OVER
        
        # 关卡完成（Boss被击败）
        if self.level_manager.is_level_complete():
            self.level_manager.unlock_next_level()
            self.state = STATE_VICTORY
    
    def draw(self):
        """绘制游戏"""
        # 清空屏幕
        self.screen.fill(BLACK)
        
        if self.state == STATE_MENU:
            self.main_menu.draw()
        
        elif self.state == STATE_LEVEL_SELECT:
            self.level_select.draw()
        
        elif self.state == STATE_TANK_SELECT:
            self.tank_select.draw()
        
        elif self.state == STATE_PLAYING or self.state == STATE_PAUSED:
            self._draw_gameplay()
        
        elif self.state == STATE_GAME_OVER:
            self._draw_game_over()
        
        elif self.state == STATE_VICTORY:
            self._draw_victory()
        
        # 更新显示
        pygame.display.flip()
    
    def _draw_gameplay(self):
        """绘制游戏玩法"""
        # 绘制地图（不包括草丛，草丛最后绘制）
        for wall in self.level_manager.walls:
            if hasattr(wall, 'hiding') and wall.hiding:
                continue
            wall.draw(self.screen)
        
        # 绘制敌人
        for enemy in self.level_manager.enemies:
            enemy.draw(self.screen)
        
        # 绘制玩家
        if self.player and self.player.alive():
            self.player.draw(self.screen)
        
        # 绘制子弹
        self.bullets.draw(self.screen)
        self.enemy_bullets.draw(self.screen)
        
        # 绘制草丛（在顶层）
        for wall in self.level_manager.walls:
            if hasattr(wall, 'hiding') and wall.hiding:
                wall.draw(self.screen)
        
        # 绘制HUD
        self._draw_hud()
        
        # 绘制暂停界面
        if self.state == STATE_PAUSED:
            self._draw_pause_overlay()
    
    def _draw_hud(self):
        """绘制HUD"""
        # 玩家生命
        lives_text = f"生命: {self.player_lives}"
        lives_surface = self.normal_font.render(lives_text, True, GREEN)
        self.screen.blit(lives_surface, (20, 20))
        
        # 关卡信息
        level_info = self.level_manager.get_level_info()
        if level_info:
            level_text = f"关卡: {level_info['name']}"
            level_surface = self.normal_font.render(level_text, True, YELLOW)
            level_rect = level_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=20)
            self.screen.blit(level_surface, level_rect)
        
        # 敌人信息
        enemy_count = self.level_manager.enemies_remaining + len(self.level_manager.enemies)
        enemy_text = f"剩余敌人: {enemy_count}"
        enemy_surface = self.normal_font.render(enemy_text, True, RED)
        enemy_rect = enemy_surface.get_rect(right=SCREEN_WIDTH - 20, y=20)
        self.screen.blit(enemy_surface, enemy_rect)
        
        # 玩家血量（如果受伤）
        if self.player and self.player.alive():
            if self.player.health < self.player.max_health:
                health_text = f"坦克血量: {self.player.health}/{self.player.max_health}"
                health_surface = self.small_font.render(health_text, True, YELLOW)
                self.screen.blit(health_surface, (20, 50))
        
        # Boss信息
        if self.level_manager.boss and self.level_manager.boss.alive():
            boss_text = "Boss: 战斗中!"
            boss_surface = self.normal_font.render(boss_text, True, (255, 100, 100))
            boss_rect = boss_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=50)
            self.screen.blit(boss_surface, boss_rect)
    
    def _draw_pause_overlay(self):
        """绘制暂停覆盖层"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        # 暂停文本
        pause_text = "游戏暂停"
        pause_surface = self.title_font.render(pause_text, True, YELLOW)
        pause_rect = pause_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_surface, pause_rect)
        
        # 提示文本
        hints = [
            "按 ESC 或 P 继续游戏",
            "按 Q 返回主菜单"
        ]
        
        y = SCREEN_HEIGHT // 2 + 20
        for hint in hints:
            hint_surface = self.normal_font.render(hint, True, WHITE)
            hint_rect = hint_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=y)
            self.screen.blit(hint_surface, hint_rect)
            y += 40
    
    def _draw_game_over(self):
        """绘制游戏结束界面"""
        # 背景
        self.screen.fill((50, 0, 0))
        
        # 游戏结束文本
        game_over_text = "游戏结束"
        game_over_surface = self.title_font.render(game_over_text, True, RED)
        game_over_rect = game_over_surface.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
        )
        self.screen.blit(game_over_surface, game_over_rect)
        
        # 提示文本
        hint_text = "正在返回主菜单..."
        hint_surface = self.normal_font.render(hint_text, True, GRAY)
        hint_rect = hint_surface.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)
        )
        self.screen.blit(hint_surface, hint_rect)
        
        # 进度条
        progress = min(1.0, self.transition_timer / self.transition_delay)
        bar_width = 200
        bar_height = 10
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = SCREEN_HEIGHT // 2 + 80
        
        pygame.draw.rect(self.screen, DARK_GRAY,
                        (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, RED,
                        (bar_x, bar_y, bar_width * progress, bar_height))
    
    def _draw_victory(self):
        """绘制胜利界面"""
        # 背景
        self.screen.fill((0, 50, 0))
        
        # 胜利文本
        victory_text = "关卡完成!"
        victory_surface = self.title_font.render(victory_text, True, GREEN)
        victory_rect = victory_surface.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
        )
        self.screen.blit(victory_surface, victory_rect)
        
        # 关卡信息
        level_info = self.level_manager.get_level_info()
        if level_info:
            name_text = level_info['name']
            name_surface = self.subtitle_font.render(name_text, True, YELLOW)
            name_rect = name_surface.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10)
            )
            self.screen.blit(name_surface, name_rect)
        
        # 提示文本
        hint_text = "正在返回主菜单..."
        hint_surface = self.normal_font.render(hint_text, True, GRAY)
        hint_rect = hint_surface.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60)
        )
        self.screen.blit(hint_surface, hint_rect)
        
        # 进度条
        progress = min(1.0, self.transition_timer / self.transition_delay)
        bar_width = 200
        bar_height = 10
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = SCREEN_HEIGHT // 2 + 110
        
        pygame.draw.rect(self.screen, DARK_GRAY,
                        (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, GREEN,
                        (bar_x, bar_y, bar_width * progress, bar_height))
    
    def run(self):
        """运行游戏主循环"""
        running = True
        
        while running:
            # 处理事件
            running = self.handle_events()
            
            # 更新游戏逻辑
            self.update()
            
            # 绘制
            self.draw()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出
        pygame.quit()
