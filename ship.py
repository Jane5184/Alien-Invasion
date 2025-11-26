import pygame
import random
from pygame.sprite import Sprite

class Ship(Sprite):
    """增强版飞船，包含引擎火焰和护盾效果"""
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        # 加载飞船图像
        self.image = pygame.image.load('images/ship.bmp')
        self.original_image = self.image.copy()
        self.rect = self.image.get_rect()

        # 初始位置
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)

        # 移动标志
        self.moving_right = False
        self.moving_left = False
        
        # 引擎火焰效果
        self.engine_flame = []
        self.max_flame_length = 15
        
        # 护盾效果
        self.shield_active = False
        self.shield_radius = 0
        self.shield_max_radius = 30

    def center_ship(self):
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)

    def update(self):
        """更新位置和特效"""
        # 更新位置
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed
        self.rect.x = self.x
        
        # 更新引擎火焰（移动时显示）
        self.engine_flame = []
        if self.moving_right or self.moving_left:
            flame_length = int(self.max_flame_length * 1.5)
            for i in range(flame_length):
                # 火焰粒子位置
                offset_x = random.randint(-5, 5)
                offset_y = i + self.rect.height // 2
                alpha = int(255 * (1 - i / flame_length))
                self.engine_flame.append((offset_x, offset_y, alpha))
        
        # 更新护盾
        if self.shield_active:
            if self.shield_radius < self.shield_max_radius:
                self.shield_radius += 1
        else:
            if self.shield_radius > 0:
                self.shield_radius -= 2

    def draw_shield(self):
        """绘制护盾"""
        if self.shield_radius > 0:
            shield_surf = pygame.Surface((self.shield_radius*2, self.shield_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, (0, 100, 255, 80), 
                              (self.shield_radius, self.shield_radius), 
                              self.shield_radius, 2)
            # 护盾脉冲效果
            pulse_radius = self.shield_radius * 0.8
            pygame.draw.circle(shield_surf, (0, 150, 255, 40), 
                              (self.shield_radius, self.shield_radius), 
                              pulse_radius, 1)
            self.screen.blit(shield_surf, 
                           (self.rect.centerx - self.shield_radius, 
                            self.rect.centery - self.shield_radius))

    def blitme(self):
        """绘制飞船及特效"""
        # 绘制飞船
        self.screen.blit(self.image, self.rect)
        
        # 绘制引擎火焰
        for flame in self.engine_flame:
            x = self.rect.centerx + flame[0]
            y = self.rect.bottom + flame[1]
            s = pygame.Surface((3, 3), pygame.SRCALPHA)
            s.fill((255, 165, 0, flame[2]))  # 橙色火焰
            self.screen.blit(s, (x, y))
            
        # 绘制护盾
        self.draw_shield()