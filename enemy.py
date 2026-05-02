# -*- coding: utf-8 -*-
# 敌人系统
import pygame
import math
import random
from config import *
from asset_generator import AssetGenerator


class EnemyCell:
    """单个敌人细胞"""
    
    def __init__(self, enemy_type, x=None, y=None):
        self.enemy_type = enemy_type
        
        # 设置位置（如果未指定则随机）
        if x is None or y is None:
            self.x, self.y = self._get_spawn_position()
        else:
            self.x = x
            self.y = y
            
        # 根据类型设置属性
        self._setup_by_type()
        
        # 移动方向
        self.dx = random.uniform(-1, 1)
        self.dy = random.uniform(-1, 1)
        self._normalize_direction()
        
        # 行为模式
        self.behavior_mode = "wander"  # wander, chase, flee
        self.behavior_timer = 0
        self.target_change_interval = random.uniform(2.0, 5.0)
        
        # 动画
        self.animation_time = random.uniform(0, math.pi * 2)
        self.pulse_scale = 1.0
        
        # 素材生成器
        self.asset_generator = AssetGenerator()
        self.image = None
        self._update_image()
        
    def _get_spawn_position(self):
        """获取随机生成位置（屏幕边缘）"""
        # 选择从哪个边缘生成
        edge = random.choice(["top", "bottom", "left", "right"])
        margin = 50
        
        if edge == "top":
            x = random.randint(0, SCREEN_WIDTH)
            y = -margin
        elif edge == "bottom":
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT + margin
        elif edge == "left":
            x = -margin
            y = random.randint(0, SCREEN_HEIGHT)
        else:  # right
            x = SCREEN_WIDTH + margin
            y = random.randint(0, SCREEN_HEIGHT)
            
        return x, y
        
    def _setup_by_type(self):
        """根据敌人类型设置属性"""
        if self.enemy_type == "small":
            self.size = random.randint(SMALL_CELL_MIN_SIZE, SMALL_CELL_MAX_SIZE)
            self.speed = SMALL_CELL_SPEED
            self.color = random.choice([GREEN, CYAN, (100, 200, 100)])
            self.behavior_mode = "wander"
            
        elif self.enemy_type == "medium":
            self.size = random.randint(MEDIUM_CELL_MIN_SIZE, MEDIUM_CELL_MAX_SIZE)
            self.speed = MEDIUM_CELL_SPEED
            self.color = random.choice([ORANGE, YELLOW, (200, 150, 50)])
            self.behavior_mode = "wander"
            
        elif self.enemy_type == "large":
            self.size = random.randint(LARGE_CELL_MIN_SIZE, LARGE_CELL_MAX_SIZE)
            self.speed = LARGE_CELL_SPEED
            self.color = random.choice([PURPLE, PINK, (150, 50, 150)])
            self.behavior_mode = "chase"  # 大细胞会追逐玩家
            
        elif self.enemy_type == "virus":
            self.size = random.randint(20, 40)
            self.speed = VIRUS_SPEED
            self.color = RED
            self.behavior_mode = "chase"  # 病毒也会追逐玩家
            
        else:
            # 默认小细胞
            self.size = random.randint(SMALL_CELL_MIN_SIZE, SMALL_CELL_MAX_SIZE)
            self.speed = SMALL_CELL_SPEED
            self.color = GREEN
            
    def _normalize_direction(self):
        """归一化移动方向"""
        length = math.sqrt(self.dx ** 2 + self.dy ** 2)
        if length > 0:
            self.dx /= length
            self.dy /= length
            
    def _update_image(self):
        """更新图像"""
        display_size = int(self.size * self.pulse_scale)
        self.image = self.asset_generator.create_dynamic_cell(
            display_size,
            self.color,
            self.enemy_type
        )
        
    def update(self, dt, player):
        """更新敌人状态"""
        self.animation_time += dt * 2
        
        # 脉动动画
        self.pulse_scale = 1.0 + 0.02 * math.sin(self.animation_time)
        
        # 更新行为模式
        self.behavior_timer += dt
        if self.behavior_timer >= self.target_change_interval:
            self.behavior_timer = 0
            self.target_change_interval = random.uniform(2.0, 5.0)
            
            # 根据类型改变行为
            if self.enemy_type in ["large", "virus"]:
                # 大细胞和病毒总是追逐
                self.behavior_mode = "chase"
            elif self.enemy_type == "medium":
                # 中细胞有概率追逐
                if player.size < self.size * 0.8:
                    self.behavior_mode = "chase"
                else:
                    self.behavior_mode = "wander"
            else:
                # 小细胞总是游荡
                self.behavior_mode = "wander"
                
        # 计算移动方向
        if self.behavior_mode == "chase" and player:
            # 追逐玩家
            dx = player.x - self.x
            dy = player.y - self.y
            dist = math.sqrt(dx * dx + dy * dy)
            
            if dist > 0:
                # 只有当玩家在视野范围内时才追逐
                # 或者根据大小决定：如果玩家小就追，大就逃
                if self.enemy_type in ["large", "virus"]:
                    # 大细胞和病毒总是追
                    self.dx = dx / dist
                    self.dy = dy / dist
                elif player.size < self.size:
                    # 玩家比我小，追
                    self.dx = dx / dist
                    self.dy = dy / dist
                elif player.size > self.size * 1.5:
                    # 玩家比我大很多，逃
                    self.dx = -dx / dist
                    self.dy = -dy / dist
                    
        elif self.behavior_mode == "wander":
            # 随机改变方向
            if random.random() < 0.02:
                self.dx += random.uniform(-0.3, 0.3)
                self.dy += random.uniform(-0.3, 0.3)
                self._normalize_direction()
                
        # 应用移动
        self.x += self.dx * self.speed * dt * 60
        self.y += self.dy * self.speed * dt * 60
        
        # 屏幕边界检测（碰到边界反弹）
        if self.x < self.size:
            self.x = self.size
            self.dx = abs(self.dx)
        elif self.x > SCREEN_WIDTH - self.size:
            self.x = SCREEN_WIDTH - self.size
            self.dx = -abs(self.dx)
            
        if self.y < self.size:
            self.y = self.size
            self.dy = abs(self.dy)
        elif self.y > SCREEN_HEIGHT - self.size:
            self.y = SCREEN_HEIGHT - self.size
            self.dy = -abs(self.dy)
            
    def is_off_screen(self):
        """检查是否完全在屏幕外"""
        margin = 100
        return (self.x < -margin or self.x > SCREEN_WIDTH + margin or
                self.y < -margin or self.y > SCREEN_HEIGHT + margin)
                
    def draw(self, screen):
        """绘制敌人"""
        display_size = int(self.size * self.pulse_scale)
        self.image = self.asset_generator.create_dynamic_cell(
            display_size,
            self.color,
            self.enemy_type
        )
        rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(self.image, rect)


class EnemyManager:
    """敌人管理器"""
    
    def __init__(self):
        self.enemies = []
        self.asset_generator = AssetGenerator()
        
        # 生成计时器
        self.spawn_timers = {
            "small": 0,
            "medium": 0,
            "large": 0,
            "virus": 0,
        }
        
        # 生成间隔
        self.spawn_intervals = {
            "small": 0.5,
            "medium": 2.0,
            "large": 5.0,
            "virus": 8.0,
        }
        
        # 最大数量
        self.max_counts = {
            "small": MAX_SMALL_CELLS,
            "medium": MAX_MEDIUM_CELLS,
            "large": MAX_LARGE_CELLS,
            "virus": MAX_VIRUSES,
        }
        
    def spawn_initial_enemies(self):
        """生成初始敌人"""
        # 生成一些小细胞在屏幕内
        for _ in range(20):
            enemy = EnemyCell("small")
            # 重新设置位置在屏幕内
            enemy.x = random.randint(100, SCREEN_WIDTH - 100)
            enemy.y = random.randint(100, SCREEN_HEIGHT - 100)
            self.enemies.append(enemy)
            
        # 生成一些中细胞
        for _ in range(5):
            enemy = EnemyCell("medium")
            enemy.x = random.randint(100, SCREEN_WIDTH - 100)
            enemy.y = random.randint(100, SCREEN_HEIGHT - 100)
            self.enemies.append(enemy)
            
    def spawn_enemy(self, enemy_type):
        """生成单个敌人"""
        current_count = sum(1 for e in self.enemies if e.enemy_type == enemy_type)
        
        if current_count < self.max_counts[enemy_type]:
            enemy = EnemyCell(enemy_type)
            self.enemies.append(enemy)
            
    def spawn_over_time(self, dt):
        """随时间生成敌人"""
        for enemy_type in ["small", "medium", "large", "virus"]:
            self.spawn_timers[enemy_type] += dt
            
            if self.spawn_timers[enemy_type] >= self.spawn_intervals[enemy_type]:
                self.spawn_timers[enemy_type] = 0
                self.spawn_enemy(enemy_type)
                
    def update(self, dt, player):
        """更新所有敌人"""
        # 更新每个敌人
        for enemy in self.enemies[:]:
            enemy.update(dt, player)
            
            # 移除出屏的敌人
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
                
    def increase_difficulty(self, wave):
        """增加难度"""
        # 每波增加一些最大数量
        difficulty_multiplier = 1.0 + (wave - 1) * 0.2
        
        self.max_counts["small"] = int(MAX_SMALL_CELLS * difficulty_multiplier)
        self.max_counts["medium"] = int(MAX_MEDIUM_CELLS * difficulty_multiplier)
        self.max_counts["large"] = int(MAX_LARGE_CELLS * difficulty_multiplier)
        
        # 波数高时增加病毒数量
        if wave > 3:
            self.max_counts["virus"] = int(MAX_VIRUSES + (wave - 3))
            
        # 减少生成间隔
        self.spawn_intervals["small"] = max(0.2, 0.5 - (wave - 1) * 0.05)
        self.spawn_intervals["medium"] = max(1.0, 2.0 - (wave - 1) * 0.1)
        
    def draw(self, screen):
        """绘制所有敌人"""
        # 按大小排序绘制，小的在下面，大的在上面
        sorted_enemies = sorted(self.enemies, key=lambda e: e.size)
        
        for enemy in sorted_enemies:
            enemy.draw(screen)
            
    def get_count_by_type(self, enemy_type):
        """获取指定类型的敌人数量"""
        return sum(1 for e in self.enemies if e.enemy_type == enemy_type)
