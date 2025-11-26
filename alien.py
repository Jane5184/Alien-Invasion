# alien.py
import pygame
import random
from pygame.sprite import Sprite

class Alien(Sprite):
    """简化版外星人，被击中后直接消失"""
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        
        # 随机选择外星人类型
        self.alien_type = random.choice(['normal', 'fast', 'tough'])
        
        # 根据类型设置属性（移除生命值）
        if self.alien_type == 'normal':
            self.image = pygame.image.load('images/alien.bmp')
            self.points = 50
        elif self.alien_type == 'fast':
            self.image = pygame.image.load('images/alien.bmp')  # 建议替换为不同图片
            self.points = 100
            self.speed_multiplier = 1.5
        else:  # tough
            self.image = pygame.image.load('images/alien.bmp')  # 建议替换为不同图片
            self.points = 150
            self.speed_multiplier = 0.7
            
        self.original_image = self.image.copy()
        self.rect = self.image.get_rect()

        # 初始位置
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height
        self.x = float(self.rect.x)
        
        # 被锁定闪烁效果
        self.locked = False
        self.blink_timer = 0
        self.blink_state = False

    # 保持其他方法不变，但移除hit()方法

    def check_edges(self):
        screen_rect = self.screen.get_rect()
        return (self.rect.right >= screen_rect.right) or (self.rect.left <= 0)

    def update(self):
        """更新位置并处理特效"""
        # 根据类型调整速度
        speed = self.settings.alien_speed
        if hasattr(self, 'speed_multiplier'):
            speed *= self.speed_multiplier
            
        self.x += speed * self.settings.fleet_direction
        self.rect.x = self.x
        
        # 处理被锁定闪烁效果
        if self.locked:
            self.blink_timer += 1
            if self.blink_timer % 5 == 0:
                self.blink_state = not self.blink_state
                if self.blink_state:
                    # 闪烁时添加红色边框
                    s = self.original_image.copy()
                    pygame.draw.rect(s, (255,0,0), s.get_rect(), 2)
                    self.image = s
                else:
                    self.image = self.original_image.copy()
            if self.blink_timer > 30:
                self.locked = False
                self.image = self.original_image.copy()

