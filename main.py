import pygame
import sys
import os
from snake import Snake
from food import Food
from ui import HUD, Menu, Button
from effects import ParticleSystem, ScreenShake
from constants import *

class Game:
    """优化后的游戏主类"""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption('🐍 贪吃蛇 - Modern Snake Game')
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.state = STATE_MENU
        self.difficulty = 'medium'
        self.new_record = False
        
        # 游戏对象
        self.snake = Snake()
        self.food = Food()
        self.particles = ParticleSystem()
        self.shake = ScreenShake()
        self.hud = HUD()
        
        # 游戏数据
        self.score = 0
        self.high_score = self._load_high_score()
        self.speed_level = 0
        self.food_eaten = 0
        
        # 创建菜单
        self._create_menu()
        
        # 移动计时器
        self.move_interval = 1000 // DIFFICULTY_SETTINGS[self.difficulty]['speed']
        self.move_timer = 0
        
    def _create_menu(self):
        """创建主菜单"""
        buttons = [
            Button(SCREEN_WIDTH//2 - 100, 250, 200, 50, "开始游戏", 32),
            Button(SCREEN_WIDTH//2 - 100, 320, 200, 50, "难度设置", 28),
            Button(SCREEN_WIDTH//2 - 100, 390, 200, 50, "退出游戏", 28),
        ]
        self.main_menu = Menu("贪吃蛇", buttons)
        
    def _load_high_score(self):
        """加载最高分"""
        try:
            with open('high_score.txt', 'r') as f:
                return int(f.read())
        except (FileNotFoundError, ValueError):
            return 0
            
    def _save_high_score(self):
        """保存最高分"""
        with open('high_score.txt', 'w') as f:
            f.write(str(self.high_score))
            
    def _get_current_speed(self):
        """获取当前速度"""
        base_speed = DIFFICULTY_SETTINGS[self.difficulty]['speed']
        return base_speed + (self.speed_level * SPEED_INCREASE_AMOUNT)
        
    def reset_game(self):
        """重置游戏"""
        self.snake.reset()
        self.food.randomize_position()
        self.particles.clear()
        self.score = 0
        self.speed_level = 0
        self.food_eaten = 0
        self.new_record = False
        self.move_interval = 1000 // DIFFICULTY_SETTINGS[self.difficulty]['speed']
        self.state = STATE_PLAYING
        
    def spawn_food_with_effect(self):
        """生成新食物并播放特效"""
        center = self.food.get_center()
        self.particles.spawn_sparkle(center[0], center[1], COLORS['food'], 8)
        self.food.randomize_position()
        # 确保食物不在蛇身上
        while self.food.position in self.snake.positions:
            self.food.randomize_position()
            
    def update(self, dt):
        """更新游戏逻辑"""
        if self.state != STATE_PLAYING:
            return
            
        # 更新动画
        self.snake.update(dt)
        self.food.update(dt)
        self.particles.update()
        
        # 移动计时器
        self.move_timer += dt * 1000
        if self.move_timer >= self.move_interval:
            self.move_timer = 0
            self._do_move()
            
    def _do_move(self):
        """执行移动"""
        if not self.snake.move():
            # 碰撞 - 游戏结束
            self.state = STATE_GAME_OVER
            self.shake.shake(15)
            
            # 碰撞粒子效果
            head_pos = self.snake.get_head_position()
            x = head_pos[0] * GRID_SIZE + GRID_SIZE // 2 + 20
            y = head_pos[1] * GRID_SIZE + GRID_SIZE // 2 + GAME_AREA_TOP + 20
            self.particles.spawn_particles(x, y, COLORS['danger'], 20, 30, 6)
            
            # 更新最高分
            if self.score > self.high_score:
                self.high_score = self.score
                self.new_record = True
                self._save_high_score()
            return
            
        # 吃食物检测
        if self.snake.get_head_position() == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food_eaten += 1
            
            # 升级检测
            if self.food_eaten % SPEED_INCREASE_FOOD == 0 and self.speed_level < MAX_SPEED_LEVEL:
                self.speed_level += 1
                
            # 吃食物特效
            center = self.food.get_center()
            self.particles.spawn_particles(center[0], center[1], COLORS['food'], 15, 25, 5)
            self.particles.spawn_sparkle(center[0], center[1], COLORS['success'], 6)
            
            # 生成新食物
            self.spawn_food_with_effect()
            
            # 更新速度
            self.move_interval = 1000 // self._get_current_speed()
            
    def draw(self):
        """绘制游戏画面"""
        # 清空屏幕
        self.screen.fill(COLORS['background'])
        
        # 绘制游戏区域背景
        game_area = pygame.Rect(20, GAME_AREA_TOP + 20, 
                               GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE)
        pygame.draw.rect(self.screen, COLORS['background_alt'], game_area, border_radius=10)
        
        # 绘制网格线（可选）
        self._draw_grid()
        
        if self.state == STATE_MENU:
            self.main_menu.draw(self.screen)
            
        elif self.state == STATE_PLAYING:
            # 绘制HUD
            self.hud.draw(self.screen, self.score, self.high_score, 
                         self._get_current_speed(), self.speed_level, self.difficulty)
            
            # 绘制游戏对象
            self.food.draw(self.screen)
            self.snake.draw(self.screen)
            self.particles.draw(self.screen)
            
        elif self.state == STATE_PAUSED:
            # 先绘制游戏画面
            self.hud.draw(self.screen, self.score, self.high_score,
                         self._get_current_speed(), self.speed_level, self.difficulty)
            self.food.draw(self.screen)
            self.snake.draw(self.screen)
            self.particles.draw(self.screen)
            # 再绘制暂停覆盖层
            self.hud.draw_pause_overlay(self.screen)
            
        elif self.state == STATE_GAME_OVER:
            # 绘制游戏画面
            self.hud.draw(self.screen, self.score, self.high_score,
                         self._get_current_speed(), self.speed_level, self.difficulty)
            self.food.draw(self.screen)
            self.snake.draw(self.screen)
            self.particles.draw(self.screen)
            # 绘制游戏结束画面
            self.hud.draw_game_over(self.screen, self.score, self.high_score, self.new_record)
            
        pygame.display.flip()
        
    def _draw_grid(self):
        """绘制网格线"""
        for x in range(GRID_WIDTH + 1):
            x_pos = 20 + x * GRID_SIZE
            pygame.draw.line(self.screen, COLORS['grid_line'], 
                           (x_pos, GAME_AREA_TOP + 20), 
                           (x_pos, GAME_AREA_TOP + 20 + GRID_HEIGHT * GRID_SIZE))
        for y in range(GRID_HEIGHT + 1):
            y_pos = GAME_AREA_TOP + 20 + y * GRID_SIZE
            pygame.draw.line(self.screen, COLORS['grid_line'],
                           (20, y_pos),
                           (20 + GRID_WIDTH * GRID_SIZE, y_pos))
                           
    def handle_events(self):
        """处理输入事件"""
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]
        mouse_click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_click = True
                    
            if event.type == pygame.KEYDOWN:
                if self.state == STATE_PLAYING:
                    if event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                    elif event.key == pygame.K_q:
                        self.state = STATE_MENU
                    else:
                        self.snake.handle_key(event.key)
                        
                elif self.state == STATE_PAUSED:
                    if event.key == pygame.K_p:
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_q:
                        self.state = STATE_MENU
                        
                elif self.state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        self.state = STATE_MENU
                        
                elif self.state == STATE_MENU:
                    if event.key == pygame.K_q:
                        return False
                        
        # 处理菜单按钮
        if self.state == STATE_MENU:
            result = self.main_menu.update(mouse_pos, mouse_pressed, mouse_click)
            if result == 0:  # 开始游戏
                self.reset_game()
            elif result == 1:  # 难度设置
                self._cycle_difficulty()
            elif result == 2:  # 退出
                return False
                
        return True
        
    def _cycle_difficulty(self):
        """循环切换难度"""
        difficulties = list(DIFFICULTY_SETTINGS.keys())
        current_idx = difficulties.index(self.difficulty)
        self.difficulty = difficulties[(current_idx + 1) % len(difficulties)]
        # 更新按钮文字
        diff_name = DIFFICULTY_SETTINGS[self.difficulty]['name']
        self.main_menu.buttons[1].text = f"难度: {diff_name}"
        
    def run(self):
        """游戏主循环"""
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0  # 转换为秒
            
            running = self.handle_events()
            self.update(dt)
            self.draw()
            
        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    game = Game()
    game.run()
