# 粒子特效系统
import pygame
import math
import random
from config import *


class Particle:
    """单个粒子"""
    
    def __init__(self, x, y, vx, vy, color, size, lifetime, particle_type="circle"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.particle_type = particle_type
        self.rotation = random.uniform(0, math.pi * 2)
        self.rotation_speed = random.uniform(-5, 5)
        
    def update(self, dt):
        """更新粒子"""
        # 更新位置
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        
        # 应用阻力
        self.vx *= 0.98
        self.vy *= 0.98
        
        # 更新生命周期
        self.lifetime -= dt
        
        # 更新旋转
        self.rotation += self.rotation_speed * dt
        
    def is_dead(self):
        """检查粒子是否已死亡"""
        return self.lifetime <= 0
        
    def get_alpha(self):
        """获取当前透明度"""
        if self.max_lifetime <= 0:
            return 255
        # 简单的淡出效果
        life_ratio = self.lifetime / self.max_lifetime
        return int(255 * life_ratio)
        
    def draw(self, screen):
        """绘制粒子"""
        alpha = self.get_alpha()
        
        # 创建临时表面来实现透明度
        temp_surface = pygame.Surface((self.size * 4, self.size * 4), pygame.SRCALPHA)
        temp_rect = temp_surface.get_rect(center=(int(self.x), int(self.y)))
        
        # 根据类型绘制不同形状
        if self.particle_type == "circle":
            pygame.draw.circle(
                temp_surface,
                (*self.color, alpha),
                (self.size * 2, self.size * 2),
                self.size
            )
        elif self.particle_type == "star":
            # 简单的星形
            points = []
            for i in range(5):
                # 外角
                outer_angle = (i * 72 - 90) * math.pi / 180 + self.rotation
                outer_radius = self.size
                points.append((
                    self.size * 2 + math.cos(outer_angle) * outer_radius,
                    self.size * 2 + math.sin(outer_angle) * outer_radius
                ))
                # 内角
                inner_angle = ((i * 72) + 36 - 90) * math.pi / 180 + self.rotation
                inner_radius = self.size * 0.4
                points.append((
                    self.size * 2 + math.cos(inner_angle) * inner_radius,
                    self.size * 2 + math.sin(inner_angle) * inner_radius
                ))
            pygame.draw.polygon(temp_surface, (*self.color, alpha), points)
        elif self.particle_type == "line":
            # 线条粒子
            line_length = self.size * 3
            end_x = self.size * 2 + math.cos(self.rotation) * line_length
            end_y = self.size * 2 + math.sin(self.rotation) * line_length
            pygame.draw.line(
                temp_surface,
                (*self.color, alpha),
                (self.size * 2, self.size * 2),
                (end_x, end_y),
                max(1, int(self.size / 2))
            )
            
        screen.blit(temp_surface, temp_rect)


class ParticleSystem:
    """粒子系统"""
    
    def __init__(self):
        self.particles = []
        
    def create_eat_effect(self, x, y, color):
        """创建吞噬特效"""
        num_particles = 12
        
        for i in range(num_particles):
            angle = (i / num_particles) * math.pi * 2
            speed = random.uniform(2, 5)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=color,
                size=random.randint(3, 6),
                lifetime=random.uniform(0.3, 0.6),
                particle_type="circle"
            )
            self.particles.append(particle)
            
    def create_speed_effect(self, x, y):
        """创建加速特效"""
        num_particles = 20
        
        for _ in range(num_particles):
            # 随机方向，但是偏后（模拟拖尾）
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 3)
            
            particle = Particle(
                x=x + random.uniform(-20, 20),
                y=y + random.uniform(-20, 20),
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=YELLOW,
                size=random.randint(4, 8),
                lifetime=random.uniform(0.2, 0.4),
                particle_type="star"
            )
            self.particles.append(particle)
            
    def create_damage_effect(self, x, y):
        """创建伤害特效"""
        num_particles = 15
        
        for i in range(num_particles):
            angle = (i / num_particles) * math.pi * 2
            speed = random.uniform(3, 7)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=RED,
                size=random.randint(5, 10),
                lifetime=random.uniform(0.4, 0.7),
                particle_type="circle"
            )
            self.particles.append(particle)
            
    def create_split_effect(self, x, y):
        """创建分裂特效"""
        num_particles = 25
        
        for i in range(num_particles):
            angle = (i / num_particles) * math.pi * 2
            speed = random.uniform(4, 8)
            
            # 混合颜色
            colors = [CYAN, BLUE, WHITE]
            color = random.choice(colors)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=color,
                size=random.randint(4, 8),
                lifetime=random.uniform(0.5, 0.8),
                particle_type=random.choice(["circle", "star"])
            )
            self.particles.append(particle)
            
    def create_evolution_effect(self, x, y, color):
        """创建进化特效"""
        num_particles = 40
        
        for i in range(num_particles):
            angle = (i / num_particles) * math.pi * 2
            speed = random.uniform(5, 10)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=color,
                size=random.randint(5, 12),
                lifetime=random.uniform(0.6, 1.0),
                particle_type="star"
            )
            self.particles.append(particle)
            
    def create_trail_particle(self, x, y, color):
        """创建拖尾粒子"""
        particle = Particle(
            x=x + random.uniform(-5, 5),
            y=y + random.uniform(-5, 5),
            vx=random.uniform(-0.5, 0.5),
            vy=random.uniform(-0.5, 0.5),
            color=color,
            size=random.randint(2, 4),
            lifetime=random.uniform(0.2, 0.4),
            particle_type="circle"
        )
        self.particles.append(particle)
        
    def update(self, dt):
        """更新所有粒子"""
        # 更新并过滤掉已死亡的粒子
        self.particles = [p for p in self.particles if not p.is_dead()]
        
        for particle in self.particles:
            particle.update(dt)
            
    def draw(self, screen):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(screen)
            
    def clear(self):
        """清除所有粒子"""
        self.particles = []
        
    def get_particle_count(self):
        """获取当前粒子数量"""
        return len(self.particles)
