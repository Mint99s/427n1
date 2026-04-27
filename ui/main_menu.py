# -*- coding: utf-8 -*-
"""
主菜单界面
"""
import pygame
import sys
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, GRAY, DARK_GRAY, GREEN, YELLOW, RED,
    FONT_SIZE_TITLE, FONT_SIZE_SUBTITLE, FONT_SIZE_NORMAL,
    STATE_LEVEL_SELECT
)


class MainMenu:
    """主菜单类"""
    
    def __init__(self, screen):
        """
        初始化主菜单
        
        参数:
            screen: pygame屏幕表面
        """
        self.screen = screen
        self.next_state = None
        
        # 加载字体
        self._load_fonts()
        
        # 创建按钮
        self.buttons = []
        self._create_buttons()
        
        # 动画效果
        self.title_offset = 0
        self.title_direction = 1
        self.background_offset = 0
        
        # 装饰性坦克图案
        self.decor_tanks = []
        self._create_decorations()
    
    def _load_fonts(self):
        """加载字体"""
        try:
            # 尝试加载系统中文字体
            font_names = ['simhei', 'microsoftyahei', 'msyh', 'simkai', 'simsun']
            self.title_font = None
            self.subtitle_font = None
            self.normal_font = None
            
            for font_name in font_names:
                try:
                    self.title_font = pygame.font.SysFont(font_name, FONT_SIZE_TITLE, bold=True)
                    self.subtitle_font = pygame.font.SysFont(font_name, FONT_SIZE_SUBTITLE)
                    self.normal_font = pygame.font.SysFont(font_name, FONT_SIZE_NORMAL)
                    break
                except:
                    continue
            
            # 如果都失败了，使用默认字体
            if self.title_font is None:
                self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
                self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
                self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
                
        except Exception as e:
            # 最终备用方案
            self.title_font = pygame.font.Font(None, FONT_SIZE_TITLE)
            self.subtitle_font = pygame.font.Font(None, FONT_SIZE_SUBTITLE)
            self.normal_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
    
    def _create_buttons(self):
        """创建菜单按钮"""
        button_width = 250
        button_height = 60
        button_x = SCREEN_WIDTH // 2 - button_width // 2
        start_y = SCREEN_HEIGHT // 2
        
        # 开始游戏按钮
        self.buttons.append({
            'text': '开始游戏',
            'rect': pygame.Rect(button_x, start_y, button_width, button_height),
            'action': 'start',
            'hover': False,
            'color': GREEN,
            'hover_color': (50, 205, 50)
        })
        
        # 退出游戏按钮
        self.buttons.append({
            'text': '退出游戏',
            'rect': pygame.Rect(button_x, start_y + 80, button_width, button_height),
            'action': 'quit',
            'hover': False,
            'color': RED,
            'hover_color': (220, 20, 60)
        })
    
    def _create_decorations(self):
        """创建装饰性元素"""
        # 创建几个装饰性的坦克图案
        import random
        for i in range(8):
            self.decor_tanks.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'speed': random.uniform(0.5, 1.5),
                'direction': random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)]),
                'color': random.choice([GRAY, DARK_GRAY, (80, 80, 80)])
            })
    
    def handle_event(self, event):
        """
        处理事件
        
        参数:
            event: pygame事件
        """
        if event.type == pygame.MOUSEMOTION:
            # 检查鼠标悬停
            for button in self.buttons:
                button['hover'] = button['rect'].collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # 检查按钮点击
            for button in self.buttons:
                if button['rect'].collidepoint(event.pos):
                    self._handle_button_click(button['action'])
        
        elif event.type == pygame.KEYDOWN:
            # 键盘快捷键
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self._handle_button_click('start')
            elif event.key == pygame.K_ESCAPE:
                self._handle_button_click('quit')
    
    def _handle_button_click(self, action):
        """
        处理按钮点击
        
        参数:
            action: 按钮动作
        """
        if action == 'start':
            self.next_state = STATE_LEVEL_SELECT
        elif action == 'quit':
            pygame.quit()
            sys.exit()
    
    def update(self):
        """更新菜单状态"""
        # 更新标题动画
        self.title_offset += self.title_direction * 0.5
        if abs(self.title_offset) > 10:
            self.title_direction *= -1
        
        # 更新背景偏移
        self.background_offset = (self.background_offset + 0.5) % 40
        
        # 更新装饰性坦克
        for tank in self.decor_tanks:
            tank['x'] += tank['direction'][0] * tank['speed']
            tank['y'] += tank['direction'][1] * tank['speed']
            
            # 边界检测和反弹
            if tank['x'] < 0 or tank['x'] > SCREEN_WIDTH:
                tank['direction'] = (-tank['direction'][0], tank['direction'][1])
            if tank['y'] < 0 or tank['y'] > SCREEN_HEIGHT:
                tank['direction'] = (tank['direction'][0], -tank['direction'][1])
    
    def draw(self):
        """绘制主菜单"""
        # 绘制背景
        self._draw_background()
        
        # 绘制装饰性坦克
        self._draw_decorations()
        
        # 绘制标题
        self._draw_title()
        
        # 绘制副标题
        self._draw_subtitle()
        
        # 绘制按钮
        for button in self.buttons:
            self._draw_button(button)
        
        # 绘制提示信息
        self._draw_hints()
    
    def _draw_background(self):
        """绘制背景"""
        # 深色背景
        self.screen.fill((20, 30, 40))
        
        # 绘制网格线
        grid_color = (40, 50, 60)
        for x in range(0, SCREEN_WIDTH, 40):
            offset = int(self.background_offset)
            pygame.draw.line(self.screen, grid_color,
                           (x + offset, 0), (x + offset, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.line(self.screen, grid_color,
                           (0, y + offset), (SCREEN_WIDTH, y + offset), 1)
    
    def _draw_decorations(self):
        """绘制装饰性元素"""
        for tank in self.decor_tanks:
            # 绘制简化的坦克形状
            rect = pygame.Rect(tank['x'], tank['y'], 30, 30)
            pygame.draw.rect(self.screen, tank['color'], rect, 2)
            
            # 绘制炮塔
            pygame.draw.circle(self.screen, tank['color'],
                              (rect.centerx, rect.centery), 8, 1)
    
    def _draw_title(self):
        """绘制标题"""
        title_text = "坦克大战"
        
        # 绘制阴影
        shadow_surface = self.title_font.render(title_text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect(
            centerx=SCREEN_WIDTH // 2 + 3,
            centery=120 + self.title_offset + 3
        )
        self.screen.blit(shadow_surface, shadow_rect)
        
        # 绘制主标题
        title_surface = self.title_font.render(title_text, True, YELLOW)
        title_rect = title_surface.get_rect(
            centerx=SCREEN_WIDTH // 2,
            centery=120 + self.title_offset
        )
        self.screen.blit(title_surface, title_rect)
        
        # 绘制发光效果
        glow_surface = self.title_font.render(title_text, True, (255, 255, 200))
        for i in range(3):
            offset_rect = title_rect.copy()
            offset_rect.x += (i - 1) * 2
            self.screen.blit(glow_surface, offset_rect)
    
    def _draw_subtitle(self):
        """绘制副标题"""
        subtitle_text = "经典街机游戏重制版"
        subtitle_surface = self.subtitle_font.render(subtitle_text, True, (180, 180, 180))
        subtitle_rect = subtitle_surface.get_rect(
            centerx=SCREEN_WIDTH // 2,
            centery=190
        )
        self.screen.blit(subtitle_surface, subtitle_rect)
    
    def _draw_button(self, button):
        """
        绘制按钮
        
        参数:
            button: 按钮信息字典
        """
        rect = button['rect']
        color = button['hover_color'] if button['hover'] else button['color']
        
        # 绘制按钮阴影
        shadow_rect = rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(self.screen, (30, 30, 30), shadow_rect, border_radius=10)
        
        # 绘制按钮主体
        pygame.draw.rect(self.screen, color, rect, border_radius=10)
        
        # 绘制按钮边框
        border_color = WHITE if button['hover'] else (200, 200, 200)
        pygame.draw.rect(self.screen, border_color, rect, 3, border_radius=10)
        
        # 绘制按钮文字
        text_surface = self.normal_font.render(button['text'], True, WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
    
    def _draw_hints(self):
        """绘制提示信息"""
        hints = [
            "按 Enter 或 空格 开始游戏",
            "按 ESC 退出游戏"
        ]
        
        y = SCREEN_HEIGHT - 80
        for hint in hints:
            hint_surface = self.normal_font.render(hint, True, GRAY)
            hint_rect = hint_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=y)
            self.screen.blit(hint_surface, hint_rect)
            y += 30
    
    def get_next_state(self):
        """
        获取下一个状态
        
        返回:
            str: 下一个游戏状态，如果没有则返回None
        """
        state = self.next_state
        self.next_state = None
        return state
