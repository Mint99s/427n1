# -*- coding: utf-8 -*-
"""
关卡选择界面
"""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, GRAY, DARK_GRAY, GREEN, YELLOW, RED, BLUE,
    FONT_SIZE_TITLE, FONT_SIZE_SUBTITLE, FONT_SIZE_NORMAL,
    STATE_TANK_SELECT, STATE_MENU
)


class LevelSelect:
    """关卡选择类"""
    
    def __init__(self, screen, level_manager):
        """
        初始化关卡选择
        
        参数:
            screen: pygame屏幕表面
            level_manager: 关卡管理器实例
        """
        self.screen = screen
        self.level_manager = level_manager
        self.next_state = None
        self.selected_level = None
        
        # 加载字体
        self._load_fonts()
        
        # 创建关卡卡片
        self.level_cards = []
        self._create_level_cards()
        
        # 创建按钮
        self.buttons = []
        self._create_buttons()
        
        # 动画效果
        self.title_offset = 0
        self.title_direction = 1
    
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
                    self.small_font = pygame.font.SysFont(font_name, 16)
                    break
                except:
                    continue
            
            if self.title_font is None:
                self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
                self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
                self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
                self.small_font = pygame.font.Font(None, 16)
                
        except Exception as e:
            self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
            self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
            self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
            self.small_font = pygame.font.Font(None, 16)
    
    def _create_level_cards(self):
        """创建关卡卡片"""
        levels = self.level_manager.get_all_levels()
        unlocked_levels = self.level_manager.unlocked_levels
        
        # 卡片布局
        card_width = 180
        card_height = 200
        card_spacing = 40
        total_width = len(levels) * card_width + (len(levels) - 1) * card_spacing
        start_x = (SCREEN_WIDTH - total_width) // 2
        start_y = 180
        
        for i, level in enumerate(levels):
            is_unlocked = level["id"] in unlocked_levels
            x = start_x + i * (card_width + card_spacing)
            
            card = {
                'level_id': level["id"],
                'level_info': level,
                'rect': pygame.Rect(x, start_y, card_width, card_height),
                'unlocked': is_unlocked,
                'hover': False,
                'selected': False
            }
            self.level_cards.append(card)
    
    def _create_buttons(self):
        """创建按钮"""
        button_width = 150
        button_height = 50
        
        # 返回按钮
        self.buttons.append({
            'text': '返回',
            'rect': pygame.Rect(50, SCREEN_HEIGHT - 70, button_width, button_height),
            'action': 'back',
            'hover': False,
            'color': GRAY,
            'hover_color': (160, 160, 160)
        })
        
        # 开始游戏按钮（初始禁用）
        self.start_button = {
            'text': '选择坦克',
            'rect': pygame.Rect(SCREEN_WIDTH - 200, SCREEN_HEIGHT - 70, button_width, button_height),
            'action': 'next',
            'hover': False,
            'color': DARK_GRAY,
            'hover_color': DARK_GRAY,
            'enabled': False
        }
        self.buttons.append(self.start_button)
    
    def handle_event(self, event):
        """
        处理事件
        
        参数:
            event: pygame事件
        """
        if event.type == pygame.MOUSEMOTION:
            # 检查关卡卡片悬停
            for card in self.level_cards:
                card['hover'] = card['rect'].collidepoint(event.pos)
            
            # 检查按钮悬停
            for button in self.buttons:
                if button.get('enabled', True):
                    button['hover'] = button['rect'].collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # 检查关卡卡片点击
            for card in self.level_cards:
                if card['unlocked'] and card['rect'].collidepoint(event.pos):
                    self._select_level(card)
            
            # 检查按钮点击
            for button in self.buttons:
                if button.get('enabled', True) and button['rect'].collidepoint(event.pos):
                    self._handle_button_click(button['action'])
        
        elif event.type == pygame.KEYDOWN:
            # 键盘导航
            if event.key == pygame.K_LEFT:
                self._navigate_levels(-1)
            elif event.key == pygame.K_RIGHT:
                self._navigate_levels(1)
            elif event.key == pygame.K_RETURN:
                if self.selected_level is not None:
                    self._handle_button_click('next')
            elif event.key == pygame.K_ESCAPE:
                self._handle_button_click('back')
    
    def _select_level(self, card):
        """
        选择关卡
        
        参数:
            card: 关卡卡片
        """
        # 取消所有选择
        for c in self.level_cards:
            c['selected'] = False
        
        # 选中当前卡片
        card['selected'] = True
        self.selected_level = card['level_id']
        
        # 启用开始按钮
        self.start_button['enabled'] = True
        self.start_button['color'] = GREEN
        self.start_button['hover_color'] = (50, 205, 50)
    
    def _navigate_levels(self, direction):
        """
        使用键盘导航关卡
        
        参数:
            direction: 方向 (-1=左, 1=右)
        """
        unlocked_cards = [c for c in self.level_cards if c['unlocked']]
        
        if not unlocked_cards:
            return
        
        if self.selected_level is None:
            # 没有选中，选择第一个
            self._select_level(unlocked_cards[0])
            return
        
        # 找到当前选中的索引
        current_index = None
        for i, card in enumerate(unlocked_cards):
            if card['level_id'] == self.selected_level:
                current_index = i
                break
        
        if current_index is not None:
            new_index = (current_index + direction) % len(unlocked_cards)
            self._select_level(unlocked_cards[new_index])
    
    def _handle_button_click(self, action):
        """
        处理按钮点击
        
        参数:
            action: 按钮动作
        """
        if action == 'back':
            self.next_state = STATE_MENU
        elif action == 'next':
            if self.selected_level is not None:
                self.next_state = STATE_TANK_SELECT
    
    def update(self):
        """更新状态"""
        # 更新标题动画
        self.title_offset += self.title_direction * 0.3
        if abs(self.title_offset) > 5:
            self.title_direction *= -1
    
    def draw(self):
        """绘制关卡选择界面"""
        # 绘制背景
        self._draw_background()
        
        # 绘制标题
        self._draw_title()
        
        # 绘制关卡卡片
        for card in self.level_cards:
            self._draw_level_card(card)
        
        # 绘制按钮
        for button in self.buttons:
            self._draw_button(button)
        
        # 绘制提示信息
        self._draw_hints()
    
    def _draw_background(self):
        """绘制背景"""
        self.screen.fill((25, 35, 45))
        
        # 绘制装饰性线条
        for i in range(5):
            y = 100 + i * 100
            pygame.draw.line(self.screen, (40, 50, 60),
                           (0, y), (SCREEN_WIDTH, y), 1)
    
    def _draw_title(self):
        """绘制标题"""
        title_text = "选择关卡"
        
        # 阴影
        shadow_surface = self.title_font.render(title_text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect(
            centerx=SCREEN_WIDTH // 2 + 2,
            centery=80 + self.title_offset + 2
        )
        self.screen.blit(shadow_surface, shadow_rect)
        
        # 主标题
        title_surface = self.title_font.render(title_text, True, YELLOW)
        title_rect = title_surface.get_rect(
            centerx=SCREEN_WIDTH // 2,
            centery=80 + self.title_offset
        )
        self.screen.blit(title_surface, title_rect)
    
    def _draw_level_card(self, card):
        """
        绘制关卡卡片
        
        参数:
            card: 关卡卡片信息
        """
        rect = card['rect']
        is_unlocked = card['unlocked']
        is_hover = card['hover']
        is_selected = card['selected']
        level_info = card['level_info']
        
        # 卡片背景颜色
        if not is_unlocked:
            bg_color = DARK_GRAY
        elif is_selected:
            bg_color = YELLOW
        elif is_hover:
            bg_color = (80, 120, 80)
        else:
            bg_color = (50, 70, 60)
        
        # 绘制卡片阴影
        shadow_rect = rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(self.screen, (15, 25, 35), shadow_rect, border_radius=15)
        
        # 绘制卡片主体
        pygame.draw.rect(self.screen, bg_color, rect, border_radius=15)
        
        # 绘制边框
        if is_selected:
            border_color = WHITE
            border_width = 4
        elif is_hover and is_unlocked:
            border_color = (200, 200, 200)
            border_width = 3
        else:
            border_color = GRAY
            border_width = 2
        pygame.draw.rect(self.screen, border_color, rect, border_width, border_radius=15)
        
        # 绘制关卡内容
        if is_unlocked:
            # 关卡编号
            level_num_text = f"第 {level_info['id']} 关"
            level_num_surface = self.subtitle_font.render(level_num_text, True, WHITE)
            level_num_rect = level_num_surface.get_rect(
                centerx=rect.centerx,
                top=rect.top + 20
            )
            self.screen.blit(level_num_surface, level_num_rect)
            
            # 关卡名称
            name_surface = self.normal_font.render(level_info['name'], True, (220, 220, 220))
            name_rect = name_surface.get_rect(
                centerx=rect.centerx,
                top=level_num_rect.bottom + 10
            )
            self.screen.blit(name_surface, name_rect)
            
            # 敌人数量
            enemy_text = f"敌人: {level_info['enemy_count']} 个"
            enemy_surface = self.small_font.render(enemy_text, True, (180, 180, 180))
            enemy_rect = enemy_surface.get_rect(
                centerx=rect.centerx,
                top=name_rect.bottom + 30
            )
            self.screen.blit(enemy_surface, enemy_rect)
            
            # Boss信息
            boss_text = f"Boss: {level_info['boss_type'].upper()}"
            boss_surface = self.small_font.render(boss_text, True, RED)
            boss_rect = boss_surface.get_rect(
                centerx=rect.centerx,
                top=enemy_rect.bottom + 10
            )
            self.screen.blit(boss_surface, boss_rect)
        else:
            # 锁定状态
            lock_text = "🔒 未解锁"
            lock_surface = self.normal_font.render(lock_text, True, GRAY)
            lock_rect = lock_surface.get_rect(center=rect.center)
            self.screen.blit(lock_surface, lock_rect)
            
            # 提示信息
            hint_text = "完成前一关解锁"
            hint_surface = self.small_font.render(hint_text, True, DARK_GRAY)
            hint_rect = hint_surface.get_rect(
                centerx=rect.centerx,
                top=lock_rect.bottom + 10
            )
            self.screen.blit(hint_surface, hint_rect)
    
    def _draw_button(self, button):
        """
        绘制按钮
        
        参数:
            button: 按钮信息
        """
        rect = button['rect']
        is_enabled = button.get('enabled', True)
        
        if is_enabled:
            color = button['hover_color'] if button['hover'] else button['color']
            text_color = WHITE
        else:
            color = DARK_GRAY
            text_color = GRAY
        
        # 绘制按钮阴影
        if is_enabled:
            shadow_rect = rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            pygame.draw.rect(self.screen, (20, 30, 40), shadow_rect, border_radius=8)
        
        # 绘制按钮主体
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        
        # 绘制边框
        border_color = WHITE if button.get('hover', False) and is_enabled else (150, 150, 150)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)
        
        # 绘制文字
        text_surface = self.normal_font.render(button['text'], True, text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
    
    def _draw_hints(self):
        """绘制提示信息"""
        hints = [
            "← → 选择关卡  Enter 确认  ESC 返回"
        ]
        
        y = SCREEN_HEIGHT - 40
        for hint in hints:
            hint_surface = self.small_font.render(hint, True, GRAY)
            hint_rect = hint_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=y)
            self.screen.blit(hint_surface, hint_rect)
    
    def get_next_state(self):
        """
        获取下一个状态
        
        返回:
            str: 下一个游戏状态
        """
        state = self.next_state
        self.next_state = None
        return state
    
    def get_selected_level(self):
        """
        获取选中的关卡
        
        返回:
            int: 关卡ID
        """
        return self.selected_level
