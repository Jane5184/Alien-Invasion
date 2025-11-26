import pygame
from pygame.sprite import Sprite

class Bullet(Sprite):
    """增强版子弹类，包含发射闪光和轨迹效果"""
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color
        
        # 子弹轨迹效果参数
        self.trail_points = []  # 存储轨迹点
        self.max_trail_length = 5  # 最大轨迹长度

        # 创建子弹矩形
        self.rect = pygame.Rect(0, 0, self.settings.bullet_width,
            self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop

        # 精确位置
        self.y = float(self.rect.y)
        
        # 发射闪光效果
        self.flash_radius = 5
        self.flash_alpha = 255

    def update(self):
        """更新子弹位置和轨迹"""
        self.y -= self.settings.bullet_speed
        self.rect.y = self.y
        
        # 更新轨迹
        self.trail_points.append((self.rect.centerx, self.rect.centery))
        if len(self.trail_points) > self.max_trail_length:
            self.trail_points.pop(0)
            
        # 衰减发射闪光
        if self.flash_alpha > 0:
            self.flash_alpha -= 15
        else:
            self.flash_alpha = 0

    def draw_bullet(self):
        """绘制子弹及特效"""
        # 绘制子弹
        pygame.draw.rect(self.screen, self.color, self.rect)
        
        # 绘制轨迹
        for i, point in enumerate(self.trail_points):
            # 轨迹逐渐变淡
            alpha = int(255 * (i / len(self.trail_points)))
            trail_color = (self.color[0], self.color[1], self.color[2], alpha)
            s = pygame.Surface((2, 2), pygame.SRCALPHA)
            s.fill(trail_color)
            self.screen.blit(s, (point[0], point[1]))
            
        # 绘制发射闪光
        if self.flash_alpha > 0:
            flash_surface = pygame.Surface((self.flash_radius*2, self.flash_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(flash_surface, 
                              (255, 255, 200, self.flash_alpha), 
                              (self.flash_radius, self.flash_radius), 
                              self.flash_radius)
            self.screen.blit(flash_surface, 
                            (self.rect.midtop[0]-self.flash_radius, 
                             self.rect.midtop[1]-self.flash_radius))