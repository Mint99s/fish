# -*- coding: utf-8 -*-
# 细胞吞噬进化游戏 - 主入口文件
import pygame
import sys
import os

# 初始化 pygame
pygame.init()
pygame.font.init()
pygame.mixer.init()

# 导入游戏模块
from config import *
from asset_generator import AssetGenerator
from player import Player
from enemy import EnemyManager
from skill import SkillManager
from evolution import EvolutionManager
from leaderboard import Leaderboard
from ui import UIManager
from particle import ParticleSystem


class Game:
    def __init__(self):
        # 设置显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_state = "menu"  # menu, playing, paused, gameover, leaderboard
        
        # 初始化组件
        self.asset_generator = AssetGenerator()
        self.assets = self.asset_generator.generate_all_assets()
        
        self.player = None
        self.enemy_manager = None
        self.skill_manager = None
        self.evolution_manager = None
        self.particle_system = ParticleSystem()
        self.ui_manager = UIManager(self.screen, self.assets)
        self.leaderboard = Leaderboard()
        
        # 游戏数据
        self.score = 0
        self.wave = 1
        self.game_time = 0
        
        # 背景
        self.background = self.assets["background"]
        
    def start_new_game(self):
        """开始新游戏"""
        self.game_state = "playing"
        self.score = 0
        self.wave = 1
        self.game_time = 0
        
        # 初始化游戏对象
        self.player = Player()
        self.enemy_manager = EnemyManager()
        self.skill_manager = SkillManager()
        self.evolution_manager = EvolutionManager()
        
        # 生成初始敌人
        self.enemy_manager.spawn_initial_enemies()
        
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            if event.type == pygame.KEYDOWN:
                if self.game_state == "menu":
                    if event.key == pygame.K_RETURN:
                        self.start_new_game()
                    elif event.key == pygame.K_l:
                        self.game_state = "leaderboard"
                        
                elif self.game_state == "playing":
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = "paused"
                    elif event.key == pygame.K_SPACE:
                        if self.skill_manager.can_use_skill("speed_boost"):
                            self.skill_manager.use_skill("speed_boost")
                            self.player.activate_speed_boost()
                            self.particle_system.create_speed_effect(self.player.x, self.player.y)
                    elif event.key == pygame.K_s:
                        if self.skill_manager.can_use_skill("split"):
                            if self.player.size >= SPLIT_MIN_SIZE:
                                self.skill_manager.use_skill("split")
                                self.player.split()
                                self.particle_system.create_split_effect(self.player.x, self.player.y)
                                
                elif self.game_state == "paused":
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        self.game_state = "playing"
                    elif event.key == pygame.K_m:
                        self.game_state = "menu"
                        
                elif self.game_state == "gameover":
                    if event.key == pygame.K_RETURN:
                        self.start_new_game()
                    elif event.key == pygame.K_m:
                        self.game_state = "menu"
                        
                elif self.game_state == "leaderboard":
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        self.game_state = "menu"
    
    def update(self, dt):
        """更新游戏逻辑"""
        if self.game_state == "playing":
            self.game_time += dt
            
            # 获取输入
            keys = pygame.key.get_pressed()
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()
            
            # 更新玩家
            self.player.update(dt, keys, mouse_pos, mouse_pressed, self.skill_manager)
            
            # 更新技能
            self.skill_manager.update(dt)
            
            # 更新敌人
            self.enemy_manager.update(dt, self.player)
            
            # 检测碰撞
            self.check_collisions()
            
            # 更新进化
            self.evolution_manager.update(self.player.size)
            
            # 更新粒子特效
            self.particle_system.update(dt)
            
            # 生成新敌人
            self.enemy_manager.spawn_over_time(dt)
            
            # 增加波次难度
            self.update_wave()
            
            # 检查游戏结束
            if self.player.size <= PLAYER_MIN_SIZE:
                self.game_over()
                
    def check_collisions(self):
        """检测碰撞"""
        # 检查玩家与敌人的碰撞
        enemies_to_remove = []
        
        for enemy in self.enemy_manager.enemies:
            # 计算距离
            dx = self.player.x - enemy.x
            dy = self.player.y - enemy.y
            distance = (dx ** 2 + dy ** 2) ** 0.5
            
            # 碰撞检测
            if distance < (self.player.size + enemy.size) / 2:
                if enemy.enemy_type == "virus":
                    # 碰到病毒 - 造成伤害
                    damage = self.player.size * VIRUS_DAMAGE_RATIO
                    self.player.size -= damage
                    self.player.size = max(self.player.size, PLAYER_MIN_SIZE)
                    self.particle_system.create_damage_effect(self.player.x, self.player.y)
                    enemies_to_remove.append(enemy)
                    
                elif self.player.size > enemy.size * 1.1:  # 玩家足够大才能吞噬
                    # 吞噬敌人
                    growth = enemy.size * SIZE_GROWTH_RATIO
                    self.player.size += growth
                    self.player.size = min(self.player.size, PLAYER_MAX_SIZE)
                    
                    # 加分
                    score_map = {
                        "small": SCORE_SMALL_CELL,
                        "medium": SCORE_MEDIUM_CELL,
                        "large": SCORE_LARGE_CELL,
                    }
                    self.score += score_map.get(enemy.enemy_type, 10)
                    
                    # 创建吞噬特效
                    self.particle_system.create_eat_effect(enemy.x, enemy.y, enemy.color)
                    enemies_to_remove.append(enemy)
                    
                elif enemy.size > self.player.size * 1.1:  # 敌人足够大才能吞噬玩家
                    # 被敌人吞噬 - 游戏结束
                    self.player.size = PLAYER_MIN_SIZE - 1
                    
        # 移除被吞噬的敌人
        for enemy in enemies_to_remove:
            if enemy in self.enemy_manager.enemies:
                self.enemy_manager.enemies.remove(enemy)
                
    def update_wave(self):
        """更新波次难度"""
        # 每30秒增加一波难度
        new_wave = int(self.game_time / 30) + 1
        if new_wave != self.wave:
            self.wave = new_wave
            # 增加敌人数量上限
            self.enemy_manager.increase_difficulty(self.wave)
            
    def game_over(self):
        """游戏结束"""
        self.game_state = "gameover"
        # 保存分数到排行榜
        self.leaderboard.add_score(self.score, self.wave, int(self.game_time))
        
    def draw(self):
        """绘制游戏画面"""
        # 绘制背景
        self.screen.blit(self.background, (0, 0))
        
        if self.game_state == "menu":
            self.ui_manager.draw_menu()
            
        elif self.game_state == "playing" or self.game_state == "paused":
            # 绘制粒子特效
            self.particle_system.draw(self.screen)
            
            # 绘制敌人
            self.enemy_manager.draw(self.screen)
            
            # 绘制玩家
            self.player.draw(self.screen, self.evolution_manager)
            
            # 绘制UI
            self.ui_manager.draw_game_ui(
                self.score, 
                self.wave, 
                self.game_time,
                self.player,
                self.skill_manager,
                self.evolution_manager
            )
            
            if self.game_state == "paused":
                self.ui_manager.draw_pause_overlay()
                
        elif self.game_state == "gameover":
            # 绘制游戏结束画面
            self.particle_system.draw(self.screen)
            self.enemy_manager.draw(self.screen)
            self.ui_manager.draw_game_over(self.score, self.wave, int(self.game_time))
            
        elif self.game_state == "leaderboard":
            self.ui_manager.draw_leaderboard(self.leaderboard.get_top_scores())
            
    def run(self):
        """游戏主循环"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 转换为秒
            
            self.handle_events()
            self.update(dt)
            self.draw()
            
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
