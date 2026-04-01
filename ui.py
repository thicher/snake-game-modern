import pygame
from constants import *

class Button:
    """现代化按钮组件"""
    def __init__(self, x, y, width, height, text, font_size=28, 
                 color_key='button_bg', hover_key='button_hover', 
                 text_color_key='text_primary'):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = pygame.font.Font(None, font_size)
        self.color_key = color_key
        self.hover_key = hover_key
        self.text_color_key = text_color_key
        self.hovered = False
        self.clicked = False
        self.animation_scale = 1.0
        
    def update(self, mouse_pos, mouse_pressed):
        """更新按钮状态"""
        self.hovered = self.rect.collidepoint(mouse_pos)
        
        # 点击动画
        if self.hovered and mouse_pressed:
            self.clicked = True
            self.animation_scale = 0.95
        else:
            self.clicked = False
            if self.hovered:
                self.animation_scale = min(1.05, self.animation_scale + 0.01)
            else:
                self.animation_scale = max(1.0, self.animation_scale - 0.02)
                
    def draw(self, surface):
        """绘制按钮"""
        # 计算动画后的尺寸
        anim_width = int(self.rect.width * self.animation_scale)
        anim_height = int(self.rect.height * self.animation_scale)
        anim_x = self.rect.x + (self.rect.width - anim_width) // 2
        anim_y = self.rect.y + (self.rect.height - anim_height) // 2
        anim_rect = pygame.Rect(anim_x, anim_y, anim_width, anim_height)
        
        # 选择颜色
        color = COLORS[self.hover_key] if self.hovered else COLORS[self.color_key]
        
        # 绘制阴影
        shadow_rect = anim_rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(surface, (0, 0, 0, 100), shadow_rect, border_radius=8)
        
        # 绘制按钮主体
        pygame.draw.rect(surface, color, anim_rect, border_radius=8)
        
        # 绘制边框
        border_color = COLORS['primary_light'] if self.hovered else COLORS['panel_border']
        pygame.draw.rect(surface, border_color, anim_rect, width=2, border_radius=8)
        
        # 绘制文字
        text_surf = self.font.render(self.text, True, COLORS[self.text_color_key])
        text_rect = text_surf.get_rect(center=anim_rect.center)
        surface.blit(text_surf, text_rect)
        
    def is_clicked(self, mouse_pos, mouse_click):
        """检测是否被点击"""
        return self.rect.collidepoint(mouse_pos) and mouse_click


class Menu:
    """游戏菜单系统"""
    def __init__(self, title, buttons):
        self.title = title
        self.title_font = pygame.font.Font(None, 56)
        self.subtitle_font = pygame.font.Font(None, 28)
        self.buttons = buttons
        self.selected_index = 0
        
    def update(self, mouse_pos, mouse_pressed, mouse_click):
        """更新菜单状态"""
        for i, button in enumerate(self.buttons):
            button.update(mouse_pos, mouse_pressed)
            if button.is_clicked(mouse_pos, mouse_click):
                return i
        return None
        
    def draw(self, surface):
        """绘制菜单"""
        # 绘制半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # 绘制标题面板
        panel_rect = pygame.Rect(SCREEN_WIDTH//2 - 200, 80, 400, 120)
        pygame.draw.rect(surface, COLORS['panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(surface, COLORS['panel_border'], panel_rect, width=2, border_radius=15)
        
        # 绘制标题
        title_surf = self.title_font.render(self.title, True, COLORS['primary_light'])
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH//2, 130))
        surface.blit(title_surf, title_rect)
        
        # 绘制副标题
        subtitle_surf = self.subtitle_font.render("Modern Snake Game", True, COLORS['text_secondary'])
        subtitle_rect = subtitle_surf.get_rect(center=(SCREEN_WIDTH//2, 165))
        surface.blit(subtitle_surf, subtitle_rect)
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(surface)


class HUD:
    """游戏HUD（ Heads-Up Display ）"""
    def __init__(self):
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        
    def draw(self, surface, score, high_score, speed, speed_level, difficulty):
        """绘制顶部状态栏"""
        # 顶部背景条
        top_bar = pygame.Rect(0, 0, SCREEN_WIDTH, GAME_AREA_TOP)
        pygame.draw.rect(surface, COLORS['panel_bg'], top_bar)
        pygame.draw.line(surface, COLORS['panel_border'], (0, GAME_AREA_TOP-1), 
                        (SCREEN_WIDTH, GAME_AREA_TOP-1), 2)
        
        # 绘制Logo/标题
        title_surf = self.font_large.render("🐍 SNAKE", True, COLORS['primary_light'])
        surface.blit(title_surf, (20, 20))
        
        # 绘制分数
        score_text = f"得分: {score}"
        score_surf = self.font_medium.render(score_text, True, COLORS['success'])
        surface.blit(score_surf, (200, 25))
        
        # 绘制最高分
        high_text = f"最高: {high_score}"
        high_surf = self.font_small.render(high_text, True, COLORS['text_secondary'])
        surface.blit(high_surf, (200, 55))
        
        # 绘制速度信息
        speed_text = f"速度: {speed}"
        speed_surf = self.font_medium.render(speed_text, True, COLORS['secondary'])
        surface.blit(speed_surf, (380, 25))
        
        # 绘制等级
        level_text = f"等级 {speed_level}"
        level_surf = self.font_small.render(level_text, True, COLORS['text_secondary'])
        surface.blit(level_surf, (380, 55))
        
        # 绘制难度
        diff_name = DIFFICULTY_SETTINGS[difficulty]['name']
        diff_text = f"难度: {diff_name}"
        diff_surf = self.font_medium.render(diff_text, True, COLORS['warning'])
        surface.blit(diff_surf, (520, 25))
        
        # 绘制操作提示
        hint_text = "[P]暂停  [R]重开  [方向键]移动"
        hint_surf = self.font_small.render(hint_text, True, COLORS['text_muted'])
        surface.blit(hint_surf, (520, 65))
        
    def draw_pause_overlay(self, surface):
        """绘制暂停覆盖层"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        font = pygame.font.Font(None, 48)
        text = font.render("游戏暂停", True, COLORS['primary_light'])
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 30))
        surface.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 28)
        hint = font_small.render("按 P 键继续", True, COLORS['text_secondary'])
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
        surface.blit(hint, hint_rect)
        
    def draw_game_over(self, surface, score, high_score, new_record=False):
        """绘制游戏结束画面"""
        # 暗色背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, 0))
        
        # 游戏结束面板
        panel_rect = pygame.Rect(SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 150, 400, 300)
        pygame.draw.rect(surface, COLORS['panel_bg'], panel_rect, border_radius=20)
        pygame.draw.rect(surface, COLORS['panel_border'], panel_rect, width=3, border_radius=20)
        
        # 标题
        font_title = pygame.font.Font(None, 48)
        title_surf = font_title.render("游戏结束!", True, COLORS['danger'])
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        surface.blit(title_surf, title_rect)
        
        # 分数
        font_score = pygame.font.Font(None, 36)
        score_text = f"最终得分: {score}"
        score_surf = font_score.render(score_text, True, COLORS['text_primary'])
        score_rect = score_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 30))
        surface.blit(score_surf, score_rect)
        
        # 最高分
        high_text = f"历史最高: {high_score}"
        high_color = COLORS['success'] if new_record else COLORS['text_secondary']
        high_surf = font_score.render(high_text, True, high_color)
        high_rect = high_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 10))
        surface.blit(high_surf, high_rect)
        
        # 新纪录提示
        if new_record:
            record_font = pygame.font.Font(None, 28)
            record_surf = record_font.render("🎉 新纪录! 🎉", True, COLORS['secondary'])
            record_rect = record_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 45))
            surface.blit(record_surf, record_rect)
        
        # 操作提示
        font_hint = pygame.font.Font(None, 24)
        hint_surf = font_hint.render("按 R 重新开始  |  按 Q 退出", True, COLORS['text_muted'])
        hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 100))
        surface.blit(hint_surf, hint_rect)
