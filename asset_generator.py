# 素材生成器
# 自动生成游戏所需的所有图像素材，避免外部依赖和乱码问题

import pygame
import math
import random
from config import *


class AssetGenerator:
    def __init__(self):
        # 确保pygame已初始化
        if not pygame.get_init():
            pygame.init()
            
    def generate_background(self):
        """生成背景图片"""
        background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        background.fill((10, 20, 40))  # 深蓝色背景
        
        # 添加渐变效果
        for y in range(SCREEN_HEIGHT):
            # 创建垂直渐变
            alpha = int(20 * (y / SCREEN_HEIGHT))
            pygame.draw.line(background, (10, 30, 60), (0, y), (SCREEN_WIDTH, y))
            
        # 添加随机分布的小点（类似水中粒子）
        for _ in range(BACKGROUND_PARTICLES * 3):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(1, 3)
            color = (
                random.randint(30, 80),
                random.randint(60, 120),
                random.randint(100, 180)
            )
            pygame.draw.circle(background, color, (x, y), size)
            
        # 添加一些装饰性的圆环
        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            radius = random.randint(50, 150)
            width = random.randint(1, 3)
            color = (
                random.randint(20, 60),
                random.randint(40, 100),
                random.randint(80, 150),
            )
            pygame.draw.circle(background, color, (x, y), radius, width)
            
        return background.convert()
        
    def generate_cell_texture(self, size, color, cell_type="normal"):
        """生成细胞纹理"""
        surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        
        # 绘制主体圆形
        pygame.draw.circle(surface, color, (size, size), size)
        
        # 添加高光效果
        highlight_color = (
            min(255, color[0] + 60),
            min(255, color[1] + 60),
            min(255, color[2] + 60),
        )
        pygame.draw.circle(
            surface, 
            highlight_color, 
            (int(size * 0.7), int(size * 0.6)), 
            int(size * 0.3)
        )
        
        # 添加阴影效果
        shadow_color = (
            max(0, color[0] - 40),
            max(0, color[1] - 40),
            max(0, color[2] - 40),
        )
        pygame.draw.circle(
            surface, 
            shadow_color, 
            (int(size * 1.3), int(size * 1.4)), 
            int(size * 0.2),
            2
        )
        
        # 根据细胞类型添加特殊效果
        if cell_type == "player":
            # 玩家细胞有光圈
            pygame.draw.circle(
                surface,
                WHITE,
                (size, size),
                size + 2,
                2
            )
            
        elif cell_type == "virus":
            # 病毒有尖刺
            num_spikes = 8
            for i in range(num_spikes):
                angle = (i / num_spikes) * math.pi * 2
                outer_radius = size * 1.4
                inner_radius = size * 0.8
                
                outer_x = size + math.cos(angle) * outer_radius
                outer_y = size + math.sin(angle) * outer_radius
                inner_x = size + math.cos(angle) * inner_radius
                inner_y = size + math.sin(angle) * inner_radius
                
                # 绘制尖刺
                pygame.draw.polygon(
                    surface,
                    RED,
                    [
                        (outer_x, outer_y),
                        (inner_x - 3, inner_y + 3),
                        (inner_x + 3, inner_y - 3)
                    ]
                )
                
                # 中心添加核心
                pygame.draw.circle(
                    surface,
                    (200, 50, 50),
                    (size, size),
                    int(size * 0.4)
                )
                
        elif cell_type == "small":
            # 小细胞有简单的纹理
            pygame.draw.circle(
                surface,
                (max(0, color[0] - 20), max(0, color[1] - 20), max(0, color[2] - 20)),
                (size, size),
                int(size * 0.6),
                1
            )
            
        elif cell_type == "large":
            # 大细胞有更复杂的纹理
            for i in range(3):
                offset_x = random.randint(-int(size * 0.3), int(size * 0.3))
                offset_y = random.randint(-int(size * 0.3), int(size * 0.3))
                pygame.draw.circle(
                    surface,
                    (
                        min(255, color[0] + 30),
                        min(255, color[1] + 30),
                        min(255, color[2] + 30)
                    ),
                    (size + offset_x, size + offset_y),
                    int(size * 0.2)
                )
                
        return surface.convert_alpha()
        
    def generate_ui_elements(self):
        """生成UI元素"""
        ui_assets = {}
        
        # 技能按钮背景
        button_size = 60
        ui_assets["skill_button"] = pygame.Surface((button_size, button_size), pygame.SRCALPHA)
        pygame.draw.rect(
            ui_assets["skill_button"],
            (50, 50, 80, 200),
            (0, 0, button_size, button_size),
            border_radius=8
        )
        pygame.draw.rect(
            ui_assets["skill_button"],
            (80, 80, 120, 255),
            (2, 2, button_size - 4, button_size - 4),
            border_radius=6
        )
        
        # 冷却遮罩
        ui_assets["cooldown_overlay"] = pygame.Surface((button_size, button_size), pygame.SRCALPHA)
        pygame.draw.rect(
            ui_assets["cooldown_overlay"],
            (0, 0, 0, 180),
            (0, 0, button_size, button_size),
            border_radius=8
        )
        
        # 分数面板背景
        panel_width = 200
        panel_height = 100
        ui_assets["panel_background"] = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(
            ui_assets["panel_background"],
            (20, 30, 50, 200),
            (0, 0, panel_width, panel_height),
            border_radius=10
        )
        pygame.draw.rect(
            ui_assets["panel_background"],
            (40, 60, 90, 230),
            (2, 2, panel_width - 4, panel_height - 4),
            border_radius=8
        )
        
        # 进度条背景
        bar_width = 150
        bar_height = 20
        ui_assets["bar_background"] = pygame.Surface((bar_width, bar_height), pygame.SRCALPHA)
        pygame.draw.rect(
            ui_assets["bar_background"],
            (30, 30, 50, 200),
            (0, 0, bar_width, bar_height),
            border_radius=5
        )
        
        # 进度条填充
        ui_assets["bar_fill"] = pygame.Surface((bar_width, bar_height), pygame.SRCALPHA)
        pygame.draw.rect(
            ui_assets["bar_fill"],
            (0, 200, 100, 255),
            (0, 0, bar_width, bar_height),
            border_radius=5
        )
        
        return ui_assets
        
    def generate_particle_textures(self):
        """生成粒子特效纹理"""
        particles = {}
        
        # 圆形粒子
        for size in [4, 6, 8, 10]:
            surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, WHITE, (size, size), size)
            particles[f"circle_{size}"] = surface
            
        # 星形粒子
        star_size = 12
        surface = pygame.Surface((star_size * 2, star_size * 2), pygame.SRCALPHA)
        # 绘制简单的星形
        points = []
        for i in range(5):
            # 外角
            outer_angle = (i * 72 - 90) * math.pi / 180
            outer_radius = star_size
            points.append((
                star_size + math.cos(outer_angle) * outer_radius,
                star_size + math.sin(outer_angle) * outer_radius
            ))
            # 内角
            inner_angle = ((i * 72) + 36 - 90) * math.pi / 180
            inner_radius = star_size * 0.4
            points.append((
                star_size + math.cos(inner_angle) * inner_radius,
                star_size + math.sin(inner_angle) * inner_radius
            ))
        pygame.draw.polygon(surface, YELLOW, points)
        particles["star"] = surface
        
        # 线条粒子
        line_surface = pygame.Surface((20, 4), pygame.SRCALPHA)
        pygame.draw.rect(line_surface, CYAN, (0, 0, 20, 4))
        particles["line"] = line_surface
        
        return particles
        
    def generate_font_renderings(self):
        """生成字体渲染（避免字体文件依赖）"""
        fonts = {}
        
        # 创建不同大小的默认字体
        try:
            # 尝试使用系统字体
            fonts["small"] = pygame.font.SysFont("arial", 16)
            fonts["medium"] = pygame.font.SysFont("arial", 24)
            fonts["large"] = pygame.font.SysFont("arial", 36)
            fonts["title"] = pygame.font.SysFont("arial", 48, bold=True)
        except:
            # 如果系统字体不可用，使用默认字体
            fonts["small"] = pygame.font.Font(None, 16)
            fonts["medium"] = pygame.font.Font(None, 24)
            fonts["large"] = pygame.font.Font(None, 36)
            fonts["title"] = pygame.font.Font(None, 48)
            
        return fonts
        
    def generate_all_assets(self):
        """生成所有游戏素材"""
        assets = {
            "background": self.generate_background(),
            "ui": self.generate_ui_elements(),
            "particles": self.generate_particle_textures(),
            "fonts": self.generate_font_renderings(),
        }
        
        # 预生成一些常用的细胞纹理
        # 这些会在运行时根据大小动态调整，但我们可以预生成模板
        assets["cell_templates"] = {
            "small": self.generate_cell_texture(20, GREEN, "small"),
            "medium": self.generate_cell_texture(50, ORANGE, "medium"),
            "large": self.generate_cell_texture(100, PURPLE, "large"),
            "virus": self.generate_cell_texture(30, RED, "virus"),
            "player": self.generate_cell_texture(30, CYAN, "player"),
        }
        
        return assets
        
    def create_dynamic_cell(self, size, color, cell_type="normal"):
        """动态创建指定大小的细胞纹理"""
        return self.generate_cell_texture(size, color, cell_type)
