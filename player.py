# -*- coding: utf-8 -*-
# 玩家细胞类
import pygame
import math
from config import *
from asset_generator import AssetGenerator


class Player:
    def __init__(self):
        # 初始位置在屏幕中心
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        
        # 初始属性
        self.size = PLAYER_START_SIZE
        self.base_speed = PLAYER_START_SPEED
        self.speed = self.base_speed
        
        # 方向和速度
        self.dx = 0
        self.dy = 0
        
        # 移动模式
        self.use_mouse_control = True
        
        # 加速状态
        self.speed_boost_active = False
        self.speed_boost_timer = 0
        
        # 分裂状态
        self.is_split = False
        self.split_cells = []  # 分裂后的多个细胞
        self.split_reunite_timer = 0
        
        # 动画
        self.animation_time = 0
        self.pulse_scale = 1.0
        
        # 素材生成器
        self.asset_generator = AssetGenerator()
        self.image = None
        self._update_image()
        
    def _update_image(self):
        """更新玩家图像"""
        # 根据当前进化等级获取颜色
        from evolution import EvolutionManager
        temp_evo = EvolutionManager()
        level_data = temp_evo.get_level_data(self.size)
        color = level_data["color"]
        
        self.image = self.asset_generator.create_dynamic_cell(
            int(self.size * self.pulse_scale),
            color,
            "player"
        )
        
    def update(self, dt, keys, mouse_pos, mouse_pressed, skill_manager):
        """更新玩家状态"""
        self.animation_time += dt
        
        # 脉动动画
        self.pulse_scale = 1.0 + 0.03 * math.sin(self.animation_time * 3)
        
        # 更新加速状态
        if self.speed_boost_active:
            self.speed_boost_timer -= dt
            if self.speed_boost_timer <= 0:
                self.speed_boost_active = False
                self.speed = self.base_speed
                
        # 更新分裂状态
        if self.is_split:
            self.split_reunite_timer -= dt
            if self.split_reunite_timer <= 0:
                self._reunite()
                
        # 计算基础速度（根据大小调整）
        # 越大越慢，但有最低速度限制
        size_ratio = self.size / PLAYER_MAX_SIZE
        speed_penalty = size_ratio * 0.5  # 最大减速50%
        current_base_speed = max(1.0, self.base_speed * (1 - speed_penalty))
        
        # 应用加速倍数
        if self.speed_boost_active:
            self.speed = current_base_speed * SKILL_SPEED_BOOST_MULTIPLIER
        else:
            self.speed = current_base_speed
            
        # 限制最大速度
        self.speed = min(self.speed, PLAYER_MAX_SPEED)
        
        # 处理移动输入
        if self.use_mouse_control:
            self._update_mouse_movement(mouse_pos, mouse_pressed)
        else:
            self._update_keyboard_movement(keys)
            
        # 应用移动
        if not self.is_split:
            self.x += self.dx * dt * 60
            self.y += self.dy * dt * 60
            
            # 边界限制
            self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
            self.y = max(self.size, min(SCREEN_HEIGHT - self.size, self.y))
        else:
            # 更新分裂后的细胞
            self._update_split_cells(dt)
            
        # 自然衰减（大细胞会缓慢缩小）
        if self.size > PLAYER_START_SIZE * 1.5:
            decay = self.size * SIZE_DECAY_RATE * dt
            self.size -= decay
            self.size = max(self.size, PLAYER_MIN_SIZE)
            
        # 定期更新图像（每帧更新可能影响性能，这里简化处理）
        # 实际游戏中可能需要优化图像更新频率
        
    def _update_mouse_movement(self, mouse_pos, mouse_pressed):
        """处理鼠标控制"""
        mx, my = mouse_pos
        
        # 计算到鼠标的方向
        dx = mx - self.x
        dy = my - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # 只有当鼠标距离细胞中心有一定距离时才移动
        if distance > 10:
            # 归一化方向
            self.dx = dx / distance
            self.dy = dy / distance
        else:
            # 鼠标在细胞内，停止移动
            self.dx = 0
            self.dy = 0
            
    def _update_keyboard_movement(self, keys):
        """处理键盘控制"""
        self.dx = 0
        self.dy = 0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.dy = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.dx = 1
            
        # 归一化对角移动
        if self.dx != 0 and self.dy != 0:
            self.dx *= 0.707  # 1/sqrt(2)
            self.dy *= 0.707
            
    def _update_split_cells(self, dt):
        """更新分裂后的细胞"""
        # 简单实现：分裂后的细胞向同一方向移动并逐渐聚合
        if self.split_cells:
            # 计算平均位置作为目标
            avg_x = sum(cell["x"] for cell in self.split_cells) / len(self.split_cells)
            avg_y = sum(cell["y"] for cell in self.split_cells) / len(self.split_cells)
            
            # 更新每个分裂细胞
            for cell in self.split_cells:
                # 向鼠标方向或主方向移动
                cell["x"] += self.dx * dt * 60
                cell["y"] += self.dy * dt * 60
                
                # 同时向中心聚合
                to_center_x = avg_x - cell["x"]
                to_center_y = avg_y - cell["y"]
                dist = math.sqrt(to_center_x ** 2 + to_center_y ** 2)
                
                if dist > 5:
                    cell["x"] += (to_center_x / dist) * self.speed * dt * 30
                    cell["y"] += (to_center_y / dist) * self.speed * dt * 30
                    
                # 边界限制
                cell["x"] = max(cell["size"], min(SCREEN_WIDTH - cell["size"], cell["x"]))
                cell["y"] = max(cell["size"], min(SCREEN_HEIGHT - cell["size"], cell["y"]))
                
            # 更新主玩家位置到平均位置
            self.x = avg_x
            self.y = avg_y
            
    def _reunite(self):
        """重新聚合分裂的细胞"""
        if self.split_cells:
            # 计算总大小
            total_size = sum(cell["size"] for cell in self.split_cells)
            self.size = min(total_size, PLAYER_MAX_SIZE)
            
        self.is_split = False
        self.split_cells = []
        self.split_reunite_timer = 0
        
    def activate_speed_boost(self):
        """激活加速技能"""
        if not self.speed_boost_active:
            self.speed_boost_active = True
            self.speed_boost_timer = SKILL_SPEED_BOOST_DURATION
            
    def split(self):
        """分裂成多个细胞"""
        if self.size >= SPLIT_MIN_SIZE and not self.is_split:
            self.is_split = True
            self.split_reunite_timer = SPLIT_REUNITE_TIME
            
            # 计算每个分裂细胞的大小
            num_cells = SPLIT_CELLS
            cell_size = self.size / math.sqrt(num_cells)  # 面积平分
            
            # 创建分裂细胞
            self.split_cells = []
            for i in range(num_cells):
                # 在原位置周围分布
                angle = (i / num_cells) * math.pi * 2
                offset_distance = self.size * 0.5
                
                cell = {
                    "x": self.x + math.cos(angle) * offset_distance,
                    "y": self.y + math.sin(angle) * offset_distance,
                    "size": cell_size,
                    "color": CYAN,  # 临时颜色，实际应该根据进化等级
                }
                self.split_cells.append(cell)
                
    def get_effective_size(self):
        """获取有效大小（用于碰撞检测）"""
        if self.is_split and self.split_cells:
            # 分裂时取最大细胞的大小
            return max(cell["size"] for cell in self.split_cells)
        return self.size
        
    def get_effective_position(self):
        """获取有效位置列表（用于碰撞检测）"""
        if self.is_split and self.split_cells:
            return [(cell["x"], cell["y"]) for cell in self.split_cells]
        return [(self.x, self.y)]
        
    def draw(self, screen, evolution_manager):
        """绘制玩家"""
        # 获取当前进化等级的颜色
        level_data = evolution_manager.get_level_data(self.size)
        color = level_data["color"]
        
        if self.is_split and self.split_cells:
            # 绘制分裂后的细胞
            for cell in self.split_cells:
                # 动态生成图像
                cell_image = self.asset_generator.create_dynamic_cell(
                    int(cell["size"] * self.pulse_scale),
                    color,
                    "player"
                )
                rect = cell_image.get_rect(center=(int(cell["x"]), int(cell["y"])))
                screen.blit(cell_image, rect)
                
                # 绘制连接线
                if len(self.split_cells) > 1:
                    for other_cell in self.split_cells:
                        if cell != other_cell:
                            line_surface = pygame.Surface(
                                (SCREEN_WIDTH, SCREEN_HEIGHT), 
                                pygame.SRCALPHA
                            )
                            pygame.draw.line(
                                line_surface,
                                (*color, 100),
                                (int(cell["x"]), int(cell["y"])),
                                (int(other_cell["x"]), int(other_cell["y"])),
                                2
                            )
                            screen.blit(line_surface, (0, 0))
        else:
            # 绘制单个细胞
            display_size = int(self.size * self.pulse_scale)
            self.image = self.asset_generator.create_dynamic_cell(
                display_size,
                color,
                "player"
            )
            rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(self.image, rect)
            
        # 绘制加速效果指示器
        if self.speed_boost_active:
            # 绘制光圈
            pygame.draw.circle(
                screen,
                YELLOW,
                (int(self.x), int(self.y)),
                int(self.size * 1.3),
                3
            )
