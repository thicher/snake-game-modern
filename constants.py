import pygame
import os

# 屏幕设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
GAME_AREA_TOP = 100  # 顶部UI区域
GRID_SIZE = 20
GRID_WIDTH = (SCREEN_WIDTH - 40) // GRID_SIZE  # 留出边距
GRID_HEIGHT = (SCREEN_HEIGHT - GAME_AREA_TOP - 40) // GRID_SIZE

FPS = 60  # 提高FPS使动画更流畅

# 难度设置
DIFFICULTY_SETTINGS = {
    'easy': {'speed': 5, 'name': '简单'},
    'medium': {'speed': 8, 'name': '中等'},
    'hard': {'speed': 12, 'name': '困难'}
}

# 速度增长设置
SPEED_INCREASE_FOOD = 5
SPEED_INCREASE_AMOUNT = 2
MAX_SPEED_LEVEL = 6

# 现代化配色方案 - 深色主题
COLORS = {
    'background': (20, 20, 30),
    'background_alt': (30, 30, 45),
    'grid_line': (40, 40, 60),
    
    # 蛇的颜色 - 渐变绿色
    'snake_head': (0, 255, 128),
    'snake_body': (0, 200, 100),
    'snake_body_dark': (0, 150, 75),
    'snake_outline': (0, 100, 50),
    
    # 食物颜色 - 鲜艳红色
    'food': (255, 80, 80),
    'food_glow': (255, 120, 120),
    'food_core': (255, 200, 200),
    
    # UI颜色
    'primary': (100, 150, 255),
    'primary_light': (150, 190, 255),
    'secondary': (255, 180, 80),
    'success': (100, 255, 150),
    'danger': (255, 100, 100),
    'warning': (255, 200, 100),
    
    # 文字颜色
    'text_primary': (240, 240, 255),
    'text_secondary': (180, 180, 200),
    'text_muted': (120, 120, 140),
    
    # 面板颜色
    'panel_bg': (35, 35, 50),
    'panel_border': (60, 60, 80),
    'button_bg': (60, 70, 100),
    'button_hover': (80, 95, 140),
    'button_active': (100, 120, 180),
}

# 方向定义
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# 资源目录
ASSETS_DIR = os.path.join(os.path.dirname(__file__), 'assets')

# 游戏状态
STATE_MENU = 'menu'
STATE_PLAYING = 'playing'
STATE_PAUSED = 'paused'
STATE_GAME_OVER = 'game_over'
STATE_SETTINGS = 'settings'
