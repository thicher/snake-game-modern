import pygame
import random
import math
from constants import *

class Particle:
    """单个粒子"""
    def __init__(self, x, y, color, velocity, size, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.vx, self.vy = velocity
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.alpha = 255
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        # 渐隐效果
        self.alpha = int(255 * (self.lifetime / self.max_lifetime))
        return self.lifetime > 0
        
    def draw(self, surface):
        if self.alpha > 0:
            color_with_alpha = (*self.color[:3], self.alpha)
            # 创建带透明度的表面
            particle_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, color_with_alpha, 
                             (self.size, self.size), self.size)
            surface.blit(particle_surf, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
    """粒子系统管理器"""
    def __init__(self):
        self.particles = []
        
    def spawn_particles(self, x, y, color, count=10, spread=20, speed=3):
        """在指定位置生成粒子爆炸效果"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            velocity = (
                math.cos(angle) * random.uniform(1, speed),
                math.sin(angle) * random.uniform(1, speed)
            )
            size = random.randint(2, 5)
            lifetime = random.randint(20, 40)
            self.particles.append(Particle(x, y, color, velocity, size, lifetime))
            
    def spawn_sparkle(self, x, y, color, count=5):
        """生成闪烁效果"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            size = random.randint(1, 3)
            lifetime = random.randint(15, 30)
            self.particles.append(Particle(x, y, color, velocity, size, lifetime))
            
    def spawn_trail(self, x, y, color, count=3):
        """生成拖尾效果"""
        for _ in range(count):
            velocity = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5))
            size = random.randint(2, 4)
            lifetime = random.randint(10, 20)
            self.particles.append(Particle(x, y, color, velocity, size, lifetime))
            
    def update(self):
        """更新所有粒子"""
        self.particles = [p for p in self.particles if p.update()]
        
    def draw(self, surface):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(surface)
            
    def clear(self):
        """清除所有粒子"""
        self.particles = []


class FloatingText:
    """浮动文字效果"""
    def __init__(self, x, y, text, color, size=24, lifetime=60):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.vy = -1.5  # 向上浮动
        self.font = pygame.font.Font(None, size)
        
    def update(self):
        self.y += self.vy
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, surface):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        text_surf = self.font.render(self.text, True, self.color)
        # 创建带透明度的表面
        alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        alpha_surf.fill((255, 255, 255, alpha))
        text_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(text_surf, (int(self.x - text_surf.get_width()/2), int(self.y)))


class ScreenShake:
    """屏幕震动效果"""
    def __init__(self):
        self.shake_intensity = 0
        self.shake_decay = 0.9
        
    def shake(self, intensity=10):
        """触发震动"""
        self.shake_intensity = intensity
        
    def get_offset(self):
        """获取当前震动偏移量"""
        if self.shake_intensity > 0:
            offset_x = random.uniform(-self.shake_intensity, self.shake_intensity)
            offset_y = random.uniform(-self.shake_intensity, self.shake_intensity)
            self.shake_intensity *= self.shake_decay
            if self.shake_intensity < 0.5:
                self.shake_intensity = 0
            return (offset_x, offset_y)
        return (0, 0)
