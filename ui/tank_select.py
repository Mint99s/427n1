# -*- coding: utf-8 -*-
"""
坦克选择界面
"""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE,
    WHITE, BLACK, GRAY, DARK_GRAY, GREEN, YELLOW, RED, BLUE, ORANGE, PURPLE, CYAN,
    FONT_SIZE_TITLE, FONT_SIZE_SUBTITLE, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
    STATE_PLAYING, STATE_LEVEL_SELECT,
    TANK_TYPES
)


class TankSelect:
    """坦克选择类"""
    
    def __init__(self, screen):
        """
        初始化坦克选择
        
        参数:
            screen: pygame屏幕表面
        """
        self.screen = screen
        self.next_state = None
        self.selected_tank = "basic"
        
        # 加载字体
        self._load_fonts()
        
        # 创建坦克卡片
        self.tank_cards = []
        self._create_tank_cards()
        
        # 创建按钮
        self.buttons = []
        self._create_buttons()
        
        # 动画效果
        self.title_offset = 0
        self.title_direction = 1
        
        # 预览坦克
        self.preview_tank = None
        self.preview_direction = 0
        self.preview_rotate_timer = 0
    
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
    
    def _create_tank_cards(self):
        """创建坦克卡片"""
        tank_types = list(TANK_TYPES.items())
        
        # 卡片布局（2行2列）
        card_width = 350
        card_height = 160
        card_spacing_x = 40
        card_spacing_y = 30
        
        start_x = (SCREEN_WIDTH - (2 * card_width + card_spacing_x)) // 2
        start_y = 150
        
        for i, (tank_key, tank_info) in enumerate(tank_types):
            row = i // 2
            col = i % 2
            
            x = start_x + col * (card_width + card_spacing_x)
            y = start_y + row * (card_height + card_spacing_y)
            
            card = {
                'tank_key': tank_key,
                'tank_info': tank_info,
                'rect': pygame.Rect(x, y, card_width, card_height),
                'hover': False,
                'selected': (tank_key == self.selected_tank)
            }
            self.tank_cards.append(card)
    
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
        
        # 开始游戏按钮
        self.buttons.append({
            'text': '开始战斗',
            'rect': pygame.Rect(SCREEN_WIDTH - 200, SCREEN_HEIGHT - 70, button_width, button_height),
            'action': 'start',
            'hover': False,
            'color': GREEN,
            'hover_color': (50, 205, 50)
        })
    
    def handle_event(self, event):
        """
        处理事件
        
        参数:
            event: pygame事件
        """
        if event.type == pygame.MOUSEMOTION:
            # 检查坦克卡片悬停
            for card in self.tank_cards:
                card['hover'] = card['rect'].collidepoint(event.pos)
            
            # 检查按钮悬停
            for button in self.buttons:
                button['hover'] = button['rect'].collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # 检查坦克卡片点击
            for card in self.tank_cards:
                if card['rect'].collidepoint(event.pos):
                    self._select_tank(card)
            
            # 检查按钮点击
            for button in self.buttons:
                if button['rect'].collidepoint(event.pos):
                    self._handle_button_click(button['action'])
        
        elif event.type == pygame.KEYDOWN:
            # 键盘导航
            if event.key == pygame.K_LEFT or event.key == pygame.K_UP:
                self._navigate_tanks(-1)
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_DOWN:
                self._navigate_tanks(1)
            elif event.key == pygame.K_RETURN:
                self._handle_button_click('start')
            elif event.key == pygame.K_ESCAPE:
                self._handle_button_click('back')
    
    def _select_tank(self, card):
        """
        选择坦克
        
        参数:
            card: 坦克卡片
        """
        # 取消所有选择
        for c in self.tank_cards:
            c['selected'] = False
        
        # 选中当前卡片
        card['selected'] = True
        self.selected_tank = card['tank_key']
    
    def _navigate_tanks(self, direction):
        """
        使用键盘导航坦克
        
        参数:
            direction: 方向 (-1=上一个, 1=下一个)
        """
        tank_keys = list(TANK_TYPES.keys())
        
        # 找到当前选中的索引
        current_index = tank_keys.index(self.selected_tank)
        
        # 计算新索引
        new_index = (current_index + direction) % len(tank_keys)
        
        # 找到对应的卡片并选中
        for card in self.tank_cards:
            if card['tank_key'] == tank_keys[new_index]:
                self._select_tank(card)
                break
    
    def _handle_button_click(self, action):
        """
        处理按钮点击
        
        参数:
            action: 按钮动作
        """
        if action == 'back':
            self.next_state = STATE_LEVEL_SELECT
        elif action == 'start':
            self.next_state = STATE_PLAYING
    
    def update(self):
        """更新状态"""
        # 更新标题动画
        self.title_offset += self.title_direction * 0.3
        if abs(self.title_offset) > 5:
            self.title_direction *= -1
        
        # 更新预览旋转
        self.preview_rotate_timer += 1
        if self.preview_rotate_timer >= 60:  # 每秒旋转一次
            self.preview_rotate_timer = 0
            self.preview_direction = (self.preview_direction + 1) % 4
    
    def draw(self):
        """绘制坦克选择界面"""
        # 绘制背景
        self._draw_background()
        
        # 绘制标题
        self._draw_title()
        
        # 绘制坦克卡片
        for card in self.tank_cards:
            self._draw_tank_card(card)
        
        # 绘制按钮
        for button in self.buttons:
            self._draw_button(button)
        
        # 绘制提示信息
        self._draw_hints()
    
    def _draw_background(self):
        """绘制背景"""
        self.screen.fill((28, 38, 48))
        
        # 绘制装饰性网格
        grid_color = (45, 55, 65)
        for x in range(0, SCREEN_WIDTH, 30):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 30):
            pygame.draw.line(self.screen, grid_color, (0, y), (SCREEN_WIDTH, y), 1)
    
    def _draw_title(self):
        """绘制标题"""
        title_text = "选择你的坦克"
        
        # 阴影
        shadow_surface = self.title_font.render(title_text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect(
            centerx=SCREEN_WIDTH // 2 + 2,
            centery=70 + self.title_offset + 2
        )
        self.screen.blit(shadow_surface, shadow_rect)
        
        # 主标题
        title_surface = self.title_font.render(title_text, True, YELLOW)
        title_rect = title_surface.get_rect(
            centerx=SCREEN_WIDTH // 2,
            centery=70 + self.title_offset
        )
        self.screen.blit(title_surface, title_rect)
    
    def _draw_tank_card(self, card):
        """
        绘制坦克卡片
        
        参数:
            card: 坦克卡片信息
        """
        rect = card['rect']
        tank_info = card['tank_info']
        is_hover = card['hover']
        is_selected = card['selected']
        
        # 卡片背景颜色
        if is_selected:
            bg_color = (60, 100, 80)
        elif is_hover:
            bg_color = (55, 75, 65)
        else:
            bg_color = (45, 55, 50)
        
        # 绘制卡片阴影
        shadow_rect = rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(self.screen, (18, 28, 38), shadow_rect, border_radius=12)
        
        # 绘制卡片主体
        pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
        
        # 绘制边框
        if is_selected:
            border_color = YELLOW
            border_width = 4
        elif is_hover:
            border_color = (180, 180, 180)
            border_width = 3
        else:
            border_color = GRAY
            border_width = 2
        pygame.draw.rect(self.screen, border_color, rect, border_width, border_radius=12)
        
        # 左侧：坦克预览
        preview_size = 80
        preview_x = rect.left + 20
        preview_y = rect.centery - preview_size // 2
        
        # 绘制预览背景
        preview_bg = pygame.Rect(preview_x, preview_y, preview_size, preview_size)
        pygame.draw.rect(self.screen, (35, 45, 40), preview_bg, border_radius=8)
        
        # 绘制简化的坦克（根据颜色）
        tank_color = tank_info['color']
        tank_rect = pygame.Rect(
            preview_x + 10,
            preview_y + 10,
            preview_size - 20,
            preview_size - 20
        )
        
        # 绘制坦克主体
        pygame.draw.rect(self.screen, tank_color, tank_rect, border_radius=4)
        pygame.draw.rect(self.screen, BLACK, tank_rect, 2, border_radius=4)
        
        # 绘制炮塔
        pygame.draw.circle(self.screen, tank_color,
                          (tank_rect.centerx, tank_rect.centery), 15)
        pygame.draw.circle(self.screen, BLACK,
                          (tank_rect.centerx, tank_rect.centery), 15, 2)
        
        # 右侧：坦克信息
        info_x = preview_x + preview_size + 20
        info_width = rect.width - (info_x - rect.left)
        
        # 坦克名称
        name_surface = self.subtitle_font.render(tank_info['name'], True, WHITE)
        name_rect = name_surface.get_rect(
            left=info_x,
            top=rect.top + 15
        )
        self.screen.blit(name_surface, name_rect)
        
        # 描述
        desc_surface = self.small_font.render(tank_info['description'], True, (180, 180, 180))
        desc_rect = desc_surface.get_rect(
            left=info_x,
            top=name_rect.bottom + 5
        )
        self.screen.blit(desc_surface, desc_rect)
        
        # 属性条
        attr_y = desc_rect.bottom + 15
        attr_height = 12
        attr_spacing = 18
        
        # 速度
        self._draw_attribute_bar(
            "速度", info_x, attr_y, info_width - 20, attr_height,
            tank_info['speed'], 5, CYAN
        )
        attr_y += attr_spacing
        
        # 血量
        self._draw_attribute_bar(
            "血量", info_x, attr_y, info_width - 20, attr_height,
            tank_info['health'], 5, GREEN
        )
        attr_y += attr_spacing
        
        # 伤害
        self._draw_attribute_bar(
            "伤害", info_x, attr_y, info_width - 20, attr_height,
            tank_info['damage'], 3, RED
        )
        attr_y += attr_spacing
        
        # 射速（转换为直观值）
        fire_rate_visual = max(1, min(5, int(1500 / tank_info['fire_rate'])))
        self._draw_attribute_bar(
            "射速", info_x, attr_y, info_width - 20, attr_height,
            fire_rate_visual, 5, ORANGE
        )
    
    def _draw_attribute_bar(self, name, x, y, width, height, value, max_value, color):
        """
        绘制属性条
        
        参数:
            name: 属性名称
            x, y: 位置
            width: 总宽度
            height: 条高度
            value: 当前值
            max_value: 最大值
            color: 颜色
        """
        # 属性名称
        name_surface = self.small_font.render(name, True, (150, 150, 150))
        name_rect = name_surface.get_rect(left=x, top=y)
        self.screen.blit(name_surface, name_rect)
        
        # 条背景
        bar_x = x + 50
        bar_width = width - 50
        
        bg_rect = pygame.Rect(bar_x, y, bar_width, height)
        pygame.draw.rect(self.screen, DARK_GRAY, bg_rect, border_radius=3)
        
        # 条填充
        fill_width = int(bar_width * (value / max_value))
        fill_rect = pygame.Rect(bar_x, y, fill_width, height)
        pygame.draw.rect(self.screen, color, fill_rect, border_radius=3)
        
        # 边框
        pygame.draw.rect(self.screen, GRAY, bg_rect, 1, border_radius=3)
    
    def _draw_button(self, button):
        """
        绘制按钮
        
        参数:
            button: 按钮信息
        """
        rect = button['rect']
        color = button['hover_color'] if button['hover'] else button['color']
        
        # 绘制按钮阴影
        shadow_rect = rect.copy()
        shadow_rect.x += 2
        shadow_rect.y += 2
        pygame.draw.rect(self.screen, (20, 30, 40), shadow_rect, border_radius=8)
        
        # 绘制按钮主体
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        
        # 绘制边框
        border_color = WHITE if button['hover'] else (150, 150, 150)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)
        
        # 绘制文字
        text_surface = self.normal_font.render(button['text'], True, WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
    
    def _draw_hints(self):
        """绘制提示信息"""
        hints = [
            "← → ↑ ↓ 选择坦克  Enter 开始  ESC 返回"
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
    
    def get_selected_tank(self):
        """
        获取选中的坦克
        
        返回:
            str: 坦克类型键值
        """
        return self.selected_tank
