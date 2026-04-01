import pygame
import math
from constants import *
from effects import ParticleSystem

class Snake:
    """优化后的蛇类，带有渐变效果和动画"""
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.length = 1
        self.grow_pending = False
        self.particles = ParticleSystem()
        
        # 动画效果
        self.pulse_phase = 0
        self.move_timer = 0
        
    def get_head_position(self):
        return self.positions[0]
        
    def reset(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.length = 1
        self.grow_pending = False
        self.particles.clear()
        self.pulse_phase = 0
        
    def turn(self, direction):
        """转向，添加方向缓冲避免快速按键导致自撞"""
        # 防止180度转向
        if self.length > 1 and (direction[0] * -1, direction[1] * -1) == self.direction:
            return
        self.next_direction = direction
        
    def move(self):
        """移动蛇身"""
        # 应用缓冲的方向
        self.direction = self.next_direction
        
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_head = ((head_x + dir_x) % GRID_WIDTH, (head_y + dir_y) % GRID_HEIGHT)
        
        # 碰撞检测
        if new_head in self.positions:
            return False
            
        self.positions.insert(0, new_head)
        
        # 在尾部生成拖尾粒子
        if len(self.positions) > 1:
            tail = self.positions[-1]
            tail_x = tail[0] * GRID_SIZE + GRID_SIZE // 2 + 20
            tail_y = tail[1] * GRID_SIZE + GRID_SIZE // 2 + GAME_AREA_TOP + 20
            self.particles.spawn_trail(tail_x, tail_y, COLORS['snake_body'], 2)
        
        if self.grow_pending:
            self.grow_pending = False
            self.length += 1
        else:
            self.positions.pop()
            
        return True
        
    def grow(self):
        """增长蛇身"""
        self.grow_pending = True
        self.length += 1
        
    def update(self, dt):
        """更新动画效果"""
        self.pulse_phase += dt * 5
        self.particles.update()
        
    def draw(self, surface):
        """绘制蛇身，带有渐变和动画效果"""
        # 先绘制粒子效果
        self.particles.draw(surface)
        
        for i, pos in enumerate(self.positions):
            x = pos[0] * GRID_SIZE + 20
            y = pos[1] * GRID_SIZE + GAME_AREA_TOP + 20
            
            # 头部特殊效果
            if i == 0:
                self._draw_head(surface, x, y)
            else:
                self._draw_body_segment(surface, x, y, i)
                
    def _draw_head(self, surface, x, y):
        """绘制蛇头，带有发光效果"""
        center_x = x + GRID_SIZE // 2
        center_y = y + GRID_SIZE // 2
        
        # 发光效果（脉冲动画）
        glow_radius = int(GRID_SIZE * 0.8 + math.sin(self.pulse_phase) * 3)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        for r in range(glow_radius, 0, -2):
            alpha = int(30 * (r / glow_radius))
            pygame.draw.circle(glow_surf, (*COLORS['snake_head'][:3], alpha), 
                             (glow_radius, glow_radius), r)
        surface.blit(glow_surf, (center_x - glow_radius, center_y - glow_radius))
        
        # 头部主体（圆角矩形）
        head_rect = pygame.Rect(x + 2, y + 2, GRID_SIZE - 4, GRID_SIZE - 4)
        pygame.draw.rect(surface, COLORS['snake_head'], head_rect, border_radius=6)
        
        # 边框
        pygame.draw.rect(surface, COLORS['snake_outline'], head_rect, width=2, border_radius=6)
        
        # 眼睛（根据方向调整）
        eye_size = 4
        eye_offset = 6
        
        if self.direction == RIGHT:
            eye1 = (x + GRID_SIZE - 8, y + 6)
            eye2 = (x + GRID_SIZE - 8, y + GRID_SIZE - 10)
        elif self.direction == LEFT:
            eye1 = (x + 8, y + 6)
            eye2 = (x + 8, y + GRID_SIZE - 10)
        elif self.direction == UP:
            eye1 = (x + 6, y + 8)
            eye2 = (x + GRID_SIZE - 10, y + 8)
        else:  # DOWN
            eye1 = (x + 6, y + GRID_SIZE - 8)
            eye2 = (x + GRID_SIZE - 10, y + GRID_SIZE - 8)
            
        pygame.draw.circle(surface, (255, 255, 255), eye1, eye_size)
        pygame.draw.circle(surface, (255, 255, 255), eye2, eye_size)
        pygame.draw.circle(surface, (0, 0, 0), eye1, eye_size // 2)
        pygame.draw.circle(surface, (0, 0, 0), eye2, eye_size // 2)
        
    def _draw_body_segment(self, surface, x, y, index):
        """绘制身体段，带有渐变效果"""
        # 根据距离头部的远近调整颜色
        gradient_factor = min(1.0, index / 10)
        
        # 在颜色之间插值
        body_color = self._lerp_color(COLORS['snake_head'], COLORS['snake_body'], gradient_factor)
        
        # 圆角矩形
        segment_rect = pygame.Rect(x + 3, y + 3, GRID_SIZE - 6, GRID_SIZE - 6)
        pygame.draw.rect(surface, body_color, segment_rect, border_radius=5)
        
        # 内部高光
        highlight_rect = pygame.Rect(x + 5, y + 5, GRID_SIZE - 10, GRID_SIZE // 2 - 5)
        highlight_color = (*body_color[:3], 50)
        pygame.draw.rect(surface, highlight_color, highlight_rect, border_radius=3)
        
        # 边框
        pygame.draw.rect(surface, COLORS['snake_outline'], segment_rect, width=1, border_radius=5)
        
    def _lerp_color(self, color1, color2, t):
        """颜色线性插值"""
        return tuple(int(c1 + (c2 - c1) * t) for c1, c2 in zip(color1, color2))
        
    def handle_key(self, key):
        """处理键盘输入"""
        if key == pygame.K_UP or key == pygame.K_w:
            self.turn(UP)
        elif key == pygame.K_DOWN or key == pygame.K_s:
            self.turn(DOWN)
        elif key == pygame.K_LEFT or key == pygame.K_a:
            self.turn(LEFT)
        elif key == pygame.K_RIGHT or key == pygame.K_d:
            self.turn(RIGHT)
