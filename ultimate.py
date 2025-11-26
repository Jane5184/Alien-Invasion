import pygame
from pygame.sprite import Sprite

class UltimateBeam(Sprite):
    """飞船大招激光束"""
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = (255, 0, 255)  # 紫色激光
        
        # 创建激光束（全屏高度）
        self.rect = pygame.Rect(0, 0, 20, self.settings.screen_height)
        self.rect.midleft = ai_game.ship.rect.midright
        
        # 激光移动速度
        self.x = float(self.rect.x)
    
    def update(self):
        """向右移动激光束"""
        self.x += 10  # 快速移动
        self.rect.x = self.x
    
    def draw_beam(self):
        """绘制激光束"""
        pygame.draw.rect(self.screen, self.color, self.rect)