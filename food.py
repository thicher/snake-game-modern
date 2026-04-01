import pygame
import random
import math
from constants import *

class Food:
    """优化后的食物类，带有动画和特效"""
    def __init__(self):
        self.position = (0, 0)
        self.animation_phase = 0
        self.pulse_size = 0
        self.spawn_animation = 0
        self.randomize_position()
        
    def randomize_position(self):
        """随机化位置，并触发生成动画"""
        self.position = (
            random.randint(0, GRID_WIDTH - 1),
            random.randint(0, GRID_HEIGHT - 1)
        )
        self.spawn_animation = 0
        
    def update(self, dt):
        """更新动画效果"""
        self.animation_phase += dt * 3
        self.pulse_size = math.sin(self.animation_phase) * 3
        
        # 生成动画
        if self.spawn_animation < 1.0:
            self.spawn_animation += dt * 4
            
    def draw(self, surface):
        """绘制食物，带有发光和动画效果"""
        x = self.position[0] * GRID_SIZE + 20
        y = self.position[1] * GRID_SIZE + GAME_AREA_TOP + 20
        center_x = x + GRID_SIZE // 2
        center_y = y + GRID_SIZE // 2
        
        # 生成动画缩放
        spawn_scale = min(1.0, self.spawn_animation)
        
        # 外发光（脉冲效果）
        glow_radius = int((GRID_SIZE // 2 + 8 + self.pulse_size) * spawn_scale)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        
        # 渐变发光
        for r in range(glow_radius, 0, -3):
            alpha = int(40 * (r / glow_radius) * (0.5 + 0.5 * math.sin(self.animation_phase * 2)))
            pygame.draw.circle(glow_surf, (*COLORS['food_glow'][:3], alpha), 
                             (glow_radius, glow_radius), r)
        surface.blit(glow_surf, (center_x - glow_radius, center_y - glow_radius))
        
        # 食物主体（苹果形状）
        food_radius = int((GRID_SIZE // 2 - 2) * spawn_scale)
        
        # 主体渐变圆
        for r in range(food_radius, 0, -1):
            t = r / food_radius
            color = self._lerp_color(COLORS['food_core'], COLORS['food'], t)
            pygame.draw.circle(surface, color, (center_x, center_y), r)
            
        # 高光
        highlight_offset = food_radius // 3
        highlight_radius = food_radius // 3
        pygame.draw.circle(surface, (255, 255, 255, 150), 
                         (center_x - highlight_offset, center_y - highlight_offset), 
                         highlight_radius)
        
        # 果柄
        stem_height = int(8 * spawn_scale)
        stem_width = int(3 * spawn_scale)
        stem_x = center_x
        stem_y = center_y - food_radius - stem_height + 2
        pygame.draw.ellipse(surface, (100, 80, 60), 
                          (stem_x - stem_width//2, stem_y, stem_width, stem_height))
        
        # 小叶子
        leaf_points = [
            (center_x + 2, center_y - food_radius + 2),
            (center_x + 10, center_y - food_radius - 5),
            (center_x + 3, center_y - food_radius + 4)
        ]
        if spawn_scale > 0.5:
            pygame.draw.polygon(surface, (100, 200, 100), leaf_points)
            
    def _lerp_color(self, color1, color2, t):
        """颜色线性插值"""
        return tuple(int(c1 + (c2 - c1) * t) for c1, c2 in zip(color1, color2))
        
    def get_center(self):
        """获取中心点坐标（用于粒子效果）"""
        x = self.position[0] * GRID_SIZE + GRID_SIZE // 2 + 20
        y = self.position[1] * GRID_SIZE + GRID_SIZE // 2 + GAME_AREA_TOP + 20
        return (x, y)
