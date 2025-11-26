import pygame
import random
from pygame.sprite import Sprite

class ExplosionParticle(Sprite):
    """爆炸粒子类"""
    def __init__(self, x, y, color):
        super().__init__()
        self.size = random.randint(2, 6)
        self.color = color
        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (x, y)
        
        # 随机速度和方向
        angle = random.uniform(0, 2 * 3.14159)
        speed = random.uniform(1, 5)
        self.vel_x = speed * pygame.math.cos(angle)
        self.vel_y = speed * pygame.math.sin(angle)
        
        self.lifetime = random.randint(15, 30)
        self.alpha = 255

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.lifetime -= 1
        self.alpha = int(255 * (self.lifetime / 30))
        if self.lifetime <= 0:
            self.kill()

    def draw(self, screen):
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((self.color[0], self.color[1], self.color[2], self.alpha))
        screen.blit(s, self.rect)


class Explosion(Sprite):
    """增强版爆炸效果，包含粒子系统"""
    def __init__(self, center, base_size):
        super().__init__()
        self.center = center
        self.base_size = base_size
        self.max_radius = base_size * 2
        self.current_radius = 0
        self.expand_speed = 4
        
        # 颜色渐变
        self.start_color = (255, 0, 0)
        self.end_color = (255, 165, 0)
        
        # 粒子系统
        self.particles = pygame.sprite.Group()
        self._create_particles()

    def _create_particles(self):
        """创建爆炸粒子"""
        particle_count = 50
        for _ in range(particle_count):
            # 粒子颜色在红橙之间随机
            color = (255, random.randint(0, 165), 0)
            particle = ExplosionParticle(self.center[0], self.center[1], color)
            self.particles.add(particle)

    def update(self):
        self.current_radius += self.expand_speed
        self.particles.update()  # 更新粒子
        if self.current_radius >= self.max_radius:
            self.kill()

    def draw(self, screen):
        # 绘制爆炸光圈
        if self.current_radius > 0:
            progress = min(1.0, self.current_radius / self.max_radius)
            red = 255
            green = int(self.start_color[1] + progress * (self.end_color[1] - self.start_color[1]))
            blue = 0
            current_color = (red, green, blue)
            
            # 半透明外圈
            glow_surf = pygame.Surface((self.current_radius*2, self.current_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (red, green, blue, 50), 
                              (self.current_radius, self.current_radius), 
                              self.current_radius)
            screen.blit(glow_surf, (self.center[0]-self.current_radius, 
                                   self.center[1]-self.current_radius))
            
            # 实体圈
            pygame.draw.circle(screen, current_color, self.center, self.current_radius, 3)
            if self.current_radius > 10:
                pygame.draw.circle(screen, current_color, self.center, self.current_radius - 10, 2)
            if self.current_radius > 20:
                pygame.draw.circle(screen, current_color, self.center, self.current_radius - 20, 2)
        
        # 绘制粒子
        for particle in self.particles:
            particle.draw(screen)